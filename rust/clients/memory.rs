use anyhow::{Context, Result, anyhow};
use candid::Decode;
use ic_agent::{Agent, export::Principal, agent::AgentError};

pub struct MemoryClient {
    agent: Agent,
    canister_id: Principal,
}

impl MemoryClient {
    pub fn new(agent: Agent, canister_id: Principal) -> Self {
        Self { agent, canister_id }
    }

    pub async fn insert(&self, embedding: Vec<f32>, text: &str) -> Result<()> {
        let payload = encode_insert_args(embedding, text)?;
        let response = self
            .agent
            .update(&self.canister_id, "insert")
            .with_arg(payload)
            .call_and_wait()
            .await
            .map_err(map_agent_error)
            .context("Failed to call insert on memory canister")?;

        Decode!(&response, u32).context("Failed to decode insert response")?;
        Ok(())
    }

    pub async fn search(&self, embedding: Vec<f32>) -> Result<Vec<(f32, String)>> {
        let payload = encode_search_args(embedding)?;
        let response = self
            .agent
            .query(&self.canister_id, "search")
            .with_arg(payload)
            .call()
            .await
            .map_err(map_agent_error)
            .context("Failed to call search on memory canister")?;

        let results =
            Decode!(&response, Vec<(f32, String)>).context("Failed to decode search response")?;
        Ok(results)
    }

    pub async fn add_new_user(&self, principal: Principal, role: u8) -> Result<()> {
        let payload = encode_add_user_args(principal, role)?;
        self.agent
            .update(&self.canister_id, "add_new_user")
            .with_arg(payload)
            .call_and_wait()
            .await
            .map_err(map_agent_error)
            .context("Failed to call add_new_user on memory canister")?;

        Ok(())
    }

    pub fn canister_id(&self) -> &Principal {
        &self.canister_id
    }

}

fn map_agent_error(err: AgentError) -> anyhow::Error {
    let msg = err.to_string();
    // Check for common "out of cycles" indicators
    // Code 5 is CanisterError, and often the message explicitly mentions cycles.
    // However, exact error codes can vary by replica version/context.
    // We search for keywords.
    if msg.to_lowercase().contains("out of cycles") || msg.contains("balance") && msg.contains("threshold") {
        return anyhow!("The memory canister is out of cycles. Please ensure it has sufficient cycles to perform this operation.\nOriginal error: {}", msg);
    }
    
    // Check for Canister Error (Code 5) which might be a trap or other issue
    // We can't be too specific without parsing the generic error further, 
    // but we can provide a hint.
    if msg.contains("Code: 5") {
         return anyhow!("Canister execution failed. This might be due to a bug in the canister or out of resources.\nOriginal error: {}", msg);
    }

    anyhow::Error::new(err)
}

fn encode_insert_args(embedding: Vec<f32>, text: &str) -> Result<Vec<u8>> {
    Ok(candid::encode_args((embedding, text.to_string()))?)
}
fn encode_search_args(embedding: Vec<f32>) -> Result<Vec<u8>> {
    Ok(candid::encode_one(embedding)?)
}
fn encode_add_user_args(principal: Principal, role: u8) -> Result<Vec<u8>> {
    Ok(candid::encode_args((principal, role))?)
}
