# Production operations layer

## Generate 1–50 structured personas

```bash
python3 ops_prompt_generator.py --count 50 --format md --output armada-ops-prompts.md
python3 ops_prompt_generator.py --count 10 --format json --output armada-ops-prompts.json
```

Every prompt includes scope, authorization, evidence, confidence, defensive actions, validation, rollback, and stop-condition language. Personas cover threat modeling, purple teaming, SOC, detection, incident response, malware triage, cloud, identity, application/API, network, supply chain, code review, resilience, audit, and executive communication.

## Create and lock a private environment file

```bash
python3 env_locker.py init
python3 env_locker.py names
age-keygen -o age-identity.txt
# Copy the public recipient printed by age-keygen, then:
python3 env_locker.py lock --recipient age1... --remove-plain
```

Unlock when needed:

```bash
python3 env_locker.py unlock --path .env.age --identity age-identity.txt
```

The locker uses the external `age` tool rather than custom cryptography. It refuses to claim encryption when `age` is unavailable. `.env`, `.env.age`, identities, raw token reports, and generated prompts containing sensitive context must stay out of Git.
