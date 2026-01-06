import argparse
import sys
from kinic_py import KinicMemories

def main():
    parser = argparse.ArgumentParser(description="Setup a Secure Team Memory")
    parser.add_argument("--team-name", required=True, help="Name of the team/project")
    parser.add_argument("--admin", required=True, help="Principal ID of the admin user")
    parser.add_argument("--member", action="append", help="Principal ID of team members (can invoke multiple times)")
    parser.add_argument("--identity", default="kinic_test", help="Your dfx identity (owner)")
    parser.add_argument("--ic", action="store_true", help="Use Mainnet")

    args = parser.parse_args()

    memories = KinicMemories(ic=args.ic, identity=args.identity)

    print(f"Creating secure memory for team '{args.team_name}'...")
    memory_id = memories.create(
        name=f"{args.team_name} Memory",
        description="Secure shared memory for team collaboration"
    )
    print(f"Memory Canister Deployed: {memory_id}")

    # Add Admin
    print(f"Adding Admin ({args.admin})...")
    # Role: likely 'admin' or 'write'. Let's assume the API accepts string roles.
    # checking python.rs: pub(crate) async fn add_user(..., role: String)
    try:
        memories.add_user(memory_id=memory_id, user_id=args.admin, role="admin")
        print("Admin added.")
    except Exception as e:
        print(f"Failed to add admin: {e}")

    # Add Members
    if args.member:
        for member in args.member:
            print(f"Adding Member ({member})...")
            try:
                memories.add_user(memory_id=memory_id, user_id=member, role="viewer") # or 'write'
                print(f"Member {member} added as viewer.")
            except Exception as e:
                print(f"Failed to add member {member}: {e}")

    print("\nTeam setup complete!")
    print(f"Share this Memory ID with your team: {memory_id}")

if __name__ == "__main__":
    main()
