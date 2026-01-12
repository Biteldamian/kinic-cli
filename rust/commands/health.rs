use crate::cli::HealthArgs;
use crate::commands::CommandContext;
use anyhow::{Context, Result};
use colored::*;
use ic_agent::export::Principal;
use crate::clients::memory::MemoryClient;
use crate::embedding::fetch_embedding;
use std::time::Instant;

pub async fn handle(args: HealthArgs, ctx: &CommandContext) -> Result<()> {
    let memory_id = args.memory_id;
    println!("Checking health for memory: {}", memory_id.cyan());

    let agent = ctx.agent_factory.build().await?;
    let memory = Principal::from_text(&memory_id).context("Failed to parse canister id")?;
    let client = MemoryClient::new(agent, memory);

    let start = Instant::now();
    
    // We perform a search for a dummy term to verify the canister is responding 
    // and the vector database is operational.
    let embedding = fetch_embedding("health_check").await?;
    let _ = client.search(embedding).await?;

    let duration = start.elapsed();

    println!("{} Status: {}", "●".green(), "Online".green().bold());
    println!("  Latency: {:.2?}", duration);
    // In a real health check we might query cycle balance too if we had the method exposed nicely in MemoryClient
    // or if we used the management canister. For now, responsiveness is key.

    Ok(())
}
