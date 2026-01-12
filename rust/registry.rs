use serde::{Deserialize, Serialize};
use std::collections::HashMap;
use std::fs;
use std::path::PathBuf;
use anyhow::Result;
use dirs;

#[derive(Serialize, Deserialize, Default, Debug)]
pub struct MemoryRegistry {
    pub memories: HashMap<String, String>, // Principal -> Name
}

impl MemoryRegistry {
    pub fn new() -> Self {
        Self::load().unwrap_or_default()
    }

    fn get_path() -> PathBuf {
        let mut path = dirs::home_dir().expect("Could not find home directory");
        path.push(".kinic");
        fs::create_dir_all(&path).ok();
        path.push("memories.json");
        path
    }

    pub fn load() -> Result<Self> {
        let path = Self::get_path();
        if path.exists() {
            let content = fs::read_to_string(path)?;
            let registry = serde_json::from_str(&content)?;
            Ok(registry)
        } else {
            Ok(Self::default())
        }
    }

    pub fn save(&self) -> Result<()> {
        let path = Self::get_path();
        let content = serde_json::to_string_pretty(self)?;
        fs::write(path, content)?;
        Ok(())
    }

    pub fn get_name(&self, principal: &str) -> Option<String> {
        self.memories.get(principal).cloned()
    }

    pub fn set_name(&mut self, principal: String, name: String) -> Result<()> {
        self.memories.insert(principal, name);
        self.save()
    }
}
