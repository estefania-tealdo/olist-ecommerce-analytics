import great_expectations as gx

# Initialize a Data Context (replaces `great_expectations init`)
context = gx.get_context(mode="file", project_root_dir=".")

print("Great Expectations context created successfully")
print(f"GX version: {gx.__version__}")