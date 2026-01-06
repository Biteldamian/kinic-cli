from kinic_py import KinicMemories
import sys
import subprocess

def check_identity():
    # Ensure current identity is what we expect or just use the passed one
    pass

def main():
    print("Initializing KinicMemories...")
    identity = "kinic_test"
    
    # Verify identity exists
    try:
        subprocess.run(["dfx", "identity", "use", identity], check=True)
    except subprocess.CalledProcessError:
        print(f"Identity {identity} not found. Creating...")
        subprocess.run(["dfx", "identity", "new", identity], check=True)

    try:
        km = KinicMemories(identity, ic=False)
    except Exception as e:
        print(f"Failed to initialize KinicMemories: {e}")
        sys.exit(1)

    print("Creating memory canister...")
    try:
        memory_id = km.create("Verification Memory", "Created by verification script")
        print(f"Memory canister created: {memory_id}")
    except Exception as e:
        print(f"Failed to create memory: {e}")
        # Check balance if failure
        try:
            subprocess.run(["dfx", "--identity", identity, "balance"], check=True)
        except:
            pass
        sys.exit(1)

    tag = "verification"
    content = "# Verification\n\nThis is a test content."
    print("Inserting content...")
    try:
        chunks = km.insert_markdown(memory_id, tag, content)
        print(f"Inserted {chunks} chunks.")
    except Exception as e:
        print(f"Failed to insert content: {e}")
        sys.exit(1)

    print("Searching content...")
    try:
        results = km.search(memory_id, "Verification")
        if results:
            print("Search successful, found results:")
            for score, payload in results:
                print(f"{score:.4f} -> {payload}")
        else:
            print("Search returned no results.")
            sys.exit(1)
    except Exception as e:
        print(f"Failed to search: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
