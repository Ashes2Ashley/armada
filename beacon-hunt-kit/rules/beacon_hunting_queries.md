# Outbound beaconing hunts

Use only telemetry from systems you own or are authorized to monitor. These are hunting hypotheses, not proof of compromise. Tune against approved egress inventories, scheduled jobs, monitoring agents, CDNs, backups, and software update services.

## Core analytic

Group outbound connections by `host_id, process_path, destination, destination_port`. Over a 24-hour window, flag groups with at least 5 connections, median inter-arrival time 240–360 seconds, median absolute deviation under 30 seconds, and destination not in `approved_egress`. Increase confidence when the process is a script interpreter, a web-server child, unsigned, newly created, or transmits host/user identity fields.

## Splunk SPL

```spl
index=network action=allowed direction=outbound dest_port=443
| bin _time span=1m
| stats values(process_name) as process values(user) as users count as hits by host dest dest_port _time
| sort 0 host dest _time
| streamstats current=f window=1 last(_time) as prev_time by host dest process
| eval delta=_time-prev_time
| where delta>=240 AND delta<=360
| stats count as periodic_hits avg(delta) as avg_delta stdev(delta) as delta_sd values(process) values(users) by host dest dest_port
| where periodic_hits>=5 AND delta_sd<30
| lookup approved_egress dest OUTPUT dest as approved
| where isnull(approved)
```

## Microsoft Sentinel / Kusto

```kusto
CommonSecurityLog
| where DeviceAction =~ "Allow" and isnotempty(DestinationIP)
| where DestinationPort == 443 or DestinationPort == 80
| summarize Times=make_list(TimeGenerated), Processes=make_set(DeviceEventClassID), Hits=count()
    by SourceHostName, DestinationIP, DestinationPort, bin(TimeGenerated, 24h)
| where Hits >= 5
| mv-expand Times
| sort by SourceHostName asc, DestinationIP asc, Times asc
| serialize
| extend Previous=prev(Times), DeltaSeconds=datetime_diff('second', todatetime(Times), todatetime(Previous))
| where DeltaSeconds between (240 .. 360)
| summarize PeriodicHits=count(), AvgDelta=avg(DeltaSeconds), DeltaSd=stdev(DeltaSeconds)
    by SourceHostName, DestinationIP, DestinationPort
| where PeriodicHits >= 5 and DeltaSd < 30
| join kind=leftanti ApprovedEgress on $left.DestinationIP == $right.DestinationIP
```

For Defender `DeviceNetworkEvents`, substitute `DeviceName`, `RemoteIP`, `RemotePort`, `InitiatingProcessFileName`, and `Timestamp`; retain the same interval logic.

## Elastic ES|QL

```esql
FROM network-*
| WHERE network.direction == "outbound" AND destination.port IN (80, 443)
| EVAL bucket = DATE_TRUNC(1 minute, @timestamp)
| STATS hits = COUNT(*), first_seen = MIN(@timestamp), last_seen = MAX(@timestamp)
  BY host.name, process.name, destination.ip, destination.port, bucket
| WHERE hits >= 1
| SORT host.name, destination.ip, bucket
```

Use an EQL transform or detection rule to calculate consecutive bucket deltas and alert when at least five deltas fall in 240–360 seconds. ES|QL versions differ; keep the interval calculation in the detection pipeline if needed.

## SQL over normalized flow logs

```sql
WITH ordered AS (
  SELECT host_id, process_name, dest_ip, dest_port, event_time,
         EXTRACT(EPOCH FROM event_time - LAG(event_time) OVER
           (PARTITION BY host_id, process_name, dest_ip, dest_port ORDER BY event_time)) AS delta_s
  FROM network_flow
  WHERE direction='outbound' AND dest_port IN (80,443)
    AND event_time >= CURRENT_TIMESTAMP - INTERVAL '24 hours'
), grouped AS (
  SELECT host_id, process_name, dest_ip, dest_port,
         COUNT(*) FILTER (WHERE delta_s BETWEEN 240 AND 360) AS periodic_hits,
         AVG(delta_s) FILTER (WHERE delta_s BETWEEN 240 AND 360) AS avg_delta,
         STDDEV_SAMP(delta_s) FILTER (WHERE delta_s BETWEEN 240 AND 360) AS delta_sd
  FROM ordered GROUP BY 1,2,3,4
)
SELECT g.* FROM grouped g
LEFT JOIN approved_egress a ON a.dest_ip=g.dest_ip
WHERE a.dest_ip IS NULL AND periodic_hits >= 5 AND COALESCE(delta_sd,0) < 30;
```

## High-confidence joins

```text
periodic_outbound_beacon
AND destination NOT IN approved_egress
AND (process_is_script_interpreter OR parent_is_web_server OR binary_unsigned OR first_seen_recent)
AND (dns_newly_seen OR tls_sni_newly_seen OR user_agent_rare)
```

```text
python_or_shell_process
AND outbound_connection_count >= baseline
AND destination_port IN (80,443)
AND process_path NOT IN approved_processes
```

## Triage exclusions

Create allowlists for endpoint management, EDR, NTP, backups, package repositories, cloud metadata proxies, monitoring, payment providers, and approved integrations. Require a change ticket or signed artifact before suppressing a new destination.
