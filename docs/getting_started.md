# Getting Started with Kinic CLI (Local Development)

This guide will walk you through setting up the entire Kinic system locally on your machine, including the Internet Computer replica, core canisters, and the CLI.

## Prerequisites

1.  **DFX** (The Internet Computer SDK)
    ```bash
    sh -ci "$(curl -fsSL https://internetcomputer.org/install.sh)"
    ```
2.  **Rust Toolchain**
    ```bash
    curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
    ```
3.  **Python 3.9+** (For the SDK and examples)

---

## Step 1: Start the Local Network

Open a new terminal tab/window and run the local replica cleaner and in the background:

```bash
# Ensure you are in the project root
cd kinic-cli

# Start clean (removes old state)
dfx start --clean --background
```

You should see: `Replica API running in the background on 127.0.0.1:4943`.

---

## Step 2: Deploy Core Canisters

**Crucial Step**: Use the provided setup script. Do not run `dfx deploy` manually, as the Ledger canister requires complex initialization arguments.

```bash
# Make script executable (if needed)
chmod +x scripts/setup.sh scripts/mint.sh

# Run the setup script
./scripts/setup.sh
```

**What this does:**
1.  Creates a `default` identity to control the Ledger.
2.  Deploys the `icrc1_ledger_canister` with the correct minting account.
3.  Deploys `internet_identity` and `launcher`.
4.  Mints 100 KINIC tokens to your current identity.

---

## Step 3: Install the CLI

Now, install the `kinic-cli` binary globally so you can use it anywhere.

```bash
cargo install --path .
```

Verify it works:
```bash
kinic-cli --help
```

---

## Step 4: Create a Testing Identity (Optional but Recommended)

It's good practice to use a named identity instead of `default` for development.

```bash
# Create new identity
dfx identity new kinic_test

# Switch to it
dfx identity use kinic_test

# Mint tokens to this new identity (since setup.sh minted to your previous one)
./scripts/mint.sh $(dfx identity get-principal) 100
```

---

## Step 5: Verify Everything

Run the health check on your system using the CLI dashboard.

```bash
# Start the interactive shell
kinic-cli

# Inside the shell:
# 1. Check your balance
kinic >> balance
# Should show: 100.00 KINIC

# 2. Create a memory
kinic >> create
# Follow prompts...

# 3. Check health
kinic >> health
```

---

## Troubleshooting

### "Keychain Error: NoEntry"
This means the CLI cannot find your identity's private key in the system keychain (common on macOS).
**Fix**: The CLI now includes an **Identity Selector**. Just run `kinic-cli` and select your identity (e.g., `kinic_test`) from the list when prompted.

### "Canister ... does not belong to any subnet"
This usually happens if you try to verify setup without deploying the canisters first. Make sure you ran `./scripts/setup.sh`.

### "Out of Cycles"
If your memory canister runs out of cycles:
```bash
# Top up using dfx (standard way)
dfx ledger fabricate-cycles --cycles 10T --canister <CANISTER_ID>
```
