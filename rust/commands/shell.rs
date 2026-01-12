use crate::cli::ShellArgs;
use crate::commands::CommandContext;
use anyhow::{Result}; 
use colored::*;
use rustyline::error::ReadlineError;
use rustyline::DefaultEditor;
use std::fs;
use std::path::PathBuf;
use ic_agent::export::Principal;
use std::process::Command;

use crate::clients::launcher::{LauncherClient, State};
use crate::registry::MemoryRegistry;

// Import argument structs
use crate::cli::{SearchArgs, AskAiArgs, InsertArgs, BalanceArgs};

// Import handlers
use crate::commands::{
    search,
    ask_ai,
    insert,
    balance,
};

pub async fn handle(args: ShellArgs, context: &CommandContext) -> Result<()> {
    let mut memory_id: Option<String> = args.memory_id;
    
    // Try to load ASCII art
    let ascii_path = PathBuf::from("kinic-ascii.md");
    if ascii_path.exists() {
        if let Ok(art) = fs::read_to_string(ascii_path) {
            println!("{}", art.cyan());
        }
    } else {
        println!("{}", "Kinic Shell - Interactive Mode".cyan().bold());
    }

    let mut rl = DefaultEditor::new()?;
    if rl.load_history("history.txt").is_err() {
        // No history found
    }

    // Resolve Context (Handle Identity Selection if default fails)
    let effective_ctx_owned = match resolve_context(context, &mut rl).await {
        Ok(c) => c,
        Err(_) => {
            println!("{}", "Failed to resolve a working identity. Exiting.".red());
            return Ok(());
        }
    };
    let effective_ctx = &effective_ctx_owned;

    // List and Select Memory if not provided
    if memory_id.is_none() {
        memory_id = select_memory(effective_ctx).await?;
    }

    let mut current_id = memory_id.clone();
    let mut registry = MemoryRegistry::load().unwrap_or_default();
    
    // Refresh registry name lookup if current_id is set
    if let Some(ref id) = current_id {
        let name = registry.get_name(id).unwrap_or_else(|| "unnamed".to_string());
        println!("Connected to memory: {} ({})", name.green(), id.dimmed());
    } else {
        println!("{}", "No Active Memory selected.".yellow());
    }
    
    println!("Type 'help' for commands.");

    loop {
        let prompt_name = if let Some(ref id) = current_id {
            registry.get_name(id).unwrap_or_else(|| "unnamed".to_string())
        } else {
            "none".to_string()
        };
        
        // Show Name in prompt if available, else generic
        let readline = rl.readline(&format!("kinic ({}) >> ", prompt_name.blue()));
        match readline {
            Ok(line) => {
                let line = line.trim();
                rl.add_history_entry(line)?;
                if line.is_empty() {
                    continue;
                }

                let parts: Vec<&str> = line.split_whitespace().collect();
                match parts[0] {
                    "exit" | "quit" => break,
                    "help" => {
                        println!("Available commands:");
                        println!("  create           - Create a new memory canister");
                        println!("  use <index/id>   - Switch active memory");
                        println!("  list             - List available memories");
                        println!("  search <query>   - Search memory");
                        println!("  ask <query>      - Ask AI");
                        println!("  insert <text>    - Insert text");
                        println!("  balance          - Check token balance");
                        println!("  exit             - Exit shell");
                    }
                    "create" => {
                        // Interactive creation
                        println!("Creating new memory...");
                        let name = readline_interact(&mut rl, "Name: ")?;
                        let desc = readline_interact(&mut rl, "Description: ")?;
                        
                        println!("Deploying canister (this may take a moment)...");
                        match create_memory_interactive(effective_ctx, &name, &desc).await {
                             Ok(id) => {
                                 println!("Successfully created memory: {} ({})", name.green(), id);
                                 registry.set_name(id.clone(), name.clone())?;
                                 current_id = Some(id);
                             }
                             Err(e) => println!("Creation failed: {}", e),
                        }
                    }
                    "use" => {
                         if parts.len() < 2 {
                             println!("Usage: use <memory_id_or_index>");
                             // Re-list to show indices
                             select_memory(effective_ctx).await?; 
                             continue;
                         }
                         let target = parts[1];
                         if let Ok(new_id) = resolve_memory_selection(effective_ctx, target).await {
                             if let Some(id) = new_id {
                                 let name = registry.get_name(&id).unwrap_or_else(|| "unnamed".to_string());
                                 println!("Switched to memory: {} ({})", name.green(), id.dimmed());
                                 current_id = Some(id);
                             }
                         }
                    }
                    "list" => {
                         select_memory(effective_ctx).await?;
                         // Reload registry in case external changes?
                         registry = MemoryRegistry::load().unwrap_or_default();
                    }
                    "balance" => {
                         if let Err(e) = balance::handle(BalanceArgs{}, effective_ctx).await {
                             println!("Error: {}", e);
                         }
                    }
                    "search" => {
                        if current_id.is_none() { println!("No active memory! Use 'use <id>' or 'list' first."); continue; }
                        if parts.len() < 2 {
                            println!("Usage: search <query>");
                            continue;
                        }
                        let query = parts[1..].join(" ");
                        let args = SearchArgs {
                            memory_id: current_id.clone().unwrap(),
                            query,
                        };
                        if let Err(e) = search::handle(args, effective_ctx).await {
                             println!("Error: {}", e);
                        }
                    }
                    "ask" => {
                        if current_id.is_none() { println!("No active memory! Use 'use <id>' or 'list' first."); continue; }
                        if parts.len() < 2 {
                            println!("Usage: ask <query>");
                            continue;
                        }
                        let query = parts[1..].join(" ");
                        let args = AskAiArgs {
                            memory_id: current_id.clone().unwrap(),
                            query,
                            top_k: 5,
                        };
                        if let Err(e) = ask_ai::handle(args, effective_ctx).await {
                             println!("Error: {}", e);
                        }
                    }
                    "insert" => {
                         if current_id.is_none() { println!("No active memory! Use 'use <id>' or 'list' first."); continue; }
                         if parts.len() < 2 {
                            println!("Usage: insert <text>");
                            continue;
                        }
                        let text = parts[1..].join(" ");
                         let args = InsertArgs {
                            memory_id: current_id.clone().unwrap(),
                            tag: "shell".to_string(),
                            text: Some(text),
                            file_path: None,
                        };
                         if let Err(e) = insert::handle(args, effective_ctx).await {
                             println!("Error: {}", e);
                        }
                    }
                    _ => {
                        println!("Unknown command: {}", parts[0]);
                    }
                }
            }
            Err(ReadlineError::Interrupted) => {
                println!("CTRL-C");
                break;
            }
            Err(ReadlineError::Eof) => {
                println!("CTRL-D");
                break;
            }
            Err(err) => {
                println!("Error: {:?}", err);
                break;
            }
        }
    }
    rl.save_history("history.txt")?;
    Ok(())
}

fn readline_interact(rl: &mut DefaultEditor, prompt: &str) -> Result<String> {
    let line = rl.readline(prompt)?;
    Ok(line.trim().to_string())
}

// -------------------------------------------------------------
// Identity / Context Resolution
// -------------------------------------------------------------

async fn resolve_context(ctx: &CommandContext, rl: &mut DefaultEditor) -> Result<CommandContext> {
    // Try building to see if default works
    match ctx.agent_factory.build().await {
        Ok(_) => return Ok(ctx.clone()),
        Err(e) => {
             println!("{}", format!("Failed to connect with default identity: {}", e).yellow());
             println!("⚠️  Please select a valid identity from the list below:");
        }
    }
    
    let identities = list_dfx_identities()?;
    if identities.is_empty() {
         println!("{}", "No 'dfx' identities found or 'dfx' CLI not installed.".red());
         anyhow::bail!("No identities available.");
    }

    for (i, id) in identities.iter().enumerate() {
        println!("[{}] {}", i+1, id);
    }
    
    loop {
        let input = readline_interact(rl, "Select Identity (index or name): ")?;
        if input.is_empty() { continue; }
        
        let selected = if let Ok(idx) = input.parse::<usize>() {
            if idx > 0 && idx <= identities.len() {
                Some(identities[idx-1].clone())
            } else { None }
        } else {
            if identities.contains(&input) { Some(input) } else { None }
        };

        if let Some(identity_name) = selected {
             println!("Using identity: {}", identity_name.green());
             // Create new AgentFactory with selected identity
             let new_factory = ctx.agent_factory.with_identity(identity_name);
             let new_ctx = CommandContext { agent_factory: new_factory };
             
             // Verify it works
             if let Err(e) = new_ctx.agent_factory.build().await {
                 println!("{}", format!("Failed to build agent with selected identity: {}", e).red());
                 println!("Please select another.");
                 continue;
             }
             
             return Ok(new_ctx);
        } else {
             println!("Invalid selection.");
        }
    }
}

fn list_dfx_identities() -> Result<Vec<String>> {
    let output = Command::new("dfx")
        .args(["identity", "list"])
        .output()?;
    
    if !output.status.success() {
         return Ok(vec![]);
    }
    
    let stdout = String::from_utf8(output.stdout)?;
    let identities = stdout
        .lines()
        .map(|line| line.trim().trim_end_matches('*').trim().to_string())
        .filter(|s| !s.is_empty())
        .collect();
    Ok(identities)
}

// -------------------------------------------------------------

async fn create_memory_interactive(ctx: &CommandContext, name: &str, description: &str) -> Result<String> {
    let agent = ctx.agent_factory.build().await?;
    let client = LauncherClient::new(agent);
    
    // Check price and approve
    println!("Checking deployment price...");
    let price = client.fetch_deployment_price().await?;
    client.approve_launcher(&price).await?;
    
    // Deploy
    let id = client.deploy_memory(name, description).await?;
    Ok(id)
}


async fn select_memory(ctx: &CommandContext) -> Result<Option<String>> {
    println!("Fetching memories...");
    
    let agent = match ctx.agent_factory.build().await {
        Ok(a) => a,
        Err(e) => {
            // Should not happen if resolve_context passed, but safe guard
            println!("{}", format!("Failed to load identity: {}. Please check your configuration.", e).red());
            return Ok(None);
        }
    };
            
    let client = LauncherClient::new(agent);
    let states = match client.list_memories().await {
        Ok(s) => s,
        Err(e) => {
             println!("{}", format!("Failed to list memories: {}.", e).red());
             return Ok(None);
        }
    };
    
    let principals: Vec<String> = states
        .iter()
        .filter_map(memory_principal)
        .map(|p| p.to_text())
        .collect();

    if principals.is_empty() {
        println!("No memories found. Type 'create' to make one.");
        return Ok(None);
    }
    
    let registry = MemoryRegistry::load().unwrap_or_default();

    println!("{}", "Available Memories:".bold());
    for (idx, pid) in principals.iter().enumerate() {
        let name = registry.get_name(pid).unwrap_or_else(|| "unnamed".to_string());
        println!("[{}] {} ({})", idx + 1, name.cyan(), pid);
    }

    Ok(None) 
}

// Helper to resolve user input 'use 1' or 'use xxxxx-...'
async fn resolve_memory_selection(ctx: &CommandContext, input: &str) -> Result<Option<String>> {
    // Check if input is a valid Principal
    if Principal::from_text(input).is_ok() {
        return Ok(Some(input.to_string()));
    }
    
    // Check if it is an index
    if let Ok(idx) = input.parse::<usize>() {
        let agent = ctx.agent_factory.build().await?;
        let client = LauncherClient::new(agent);
        let states = client.list_memories().await?;
        let principals: Vec<String> = states.iter().filter_map(memory_principal).map(|p| p.to_text()).collect();
        
        if idx > 0 && idx <= principals.len() {
              return Ok(Some(principals[idx - 1].clone()));
        } else {
            println!("Invalid memory index.");
        }
    }
    Ok(None)
}


fn memory_principal(state: &State) -> Option<&Principal> {
    match state {
        State::Installation(principal, _)
        | State::SettingUp(principal)
        | State::Running(principal) => Some(principal),
        _ => None,
    }
}
