use crate::cli::{InsertBulkArgs, InsertArgs};
use crate::commands::CommandContext;
use crate::commands::insert::handle as insert_handle;
use anyhow::Result;
use colored::*;
use indicatif::{ProgressBar, ProgressStyle};
use std::fs;

pub async fn handle(args: InsertBulkArgs, ctx: &CommandContext) -> Result<()> {
    println!("Scanning directory: {}", args.dir.display().to_string().cyan());

    let mut files = Vec::new();
    if args.dir.is_dir() {
        for entry in fs::read_dir(args.dir)? {
            let entry = entry?;
            let path = entry.path();
            if path.is_file() {
                if let Some(ext) = path.extension() {
                    let ext_str = ext.to_string_lossy();
                    if ext_str == "md" || ext_str == "txt" {
                        files.push(path);
                    }
                }
            }
        }
    } else {
        println!("{}", "Provided path is not a directory".red());
        return Ok(());
    }

    let count = files.len() as u64;
    println!("Found {} files to process.", count);

    let pb = ProgressBar::new(count);
    pb.set_style(ProgressStyle::default_bar()
        .template("{spinner:.green} [{elapsed_precise}] [{bar:40.cyan/blue}] {pos}/{len} ({eta}) {msg}")?
        .progress_chars("#>-"));

    for path in files {
        let filename = path.file_name().unwrap().to_string_lossy().to_string();
        pb.set_message(filename.clone());

        // Construct arguments for the existing insert handler
        // We use the filename as the tag for now, or "bulk"
        // Let's use the filename as tag to be useful.
        let insert_args = InsertArgs {
            memory_id: args.memory_id.clone(),
            tag: filename.clone(), // Use filename as tag
            text: None,
            file_path: Some(path.clone()),
        };

        match insert_handle(insert_args, ctx).await {
            Ok(_) => {
                // Success
            },
            Err(e) => {
                pb.println(format!("{} Failed to insert {}: {}", "x".red(), filename, e));
            }
        }
        pb.inc(1);
    }

    pb.finish_with_message("Bulk insert completed");
    Ok(())
}
