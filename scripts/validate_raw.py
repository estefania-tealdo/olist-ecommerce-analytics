import great_expectations as gx
import duckdb

# Load raw data into pandas
con = duckdb.connect("data/olist.duckdb")
df_orders = con.execute("SELECT * FROM raw_orders").fetchdf()
df_order_items = con.execute("SELECT * FROM raw_order_items").fetchdf()
con.close()

# Initialize context
context = gx.get_context(mode="file", project_root_dir=".")

# --- Helpers ---
def get_or_add_suite(context, name):
    try:
        return context.suites.get(name)
    except Exception:
        return context.suites.add(gx.ExpectationSuite(name=name))

def get_or_add_datasource(context, name):
    try:
        return context.data_sources.get(name)
    except Exception:
        return context.data_sources.add_pandas(name=name)

def get_or_add_asset(ds, name):
    try:
        return ds.get_asset(name)
    except Exception:
        return ds.add_dataframe_asset(name=name)

def get_or_add_batch_def(asset, name):
    try:
        return asset.get_batch_definition(name)
    except Exception:
        return asset.add_batch_definition_whole_dataframe(name)

def get_or_add_validation_def(context, name, batch_def, suite):
    try:
        return context.validation_definitions.get(name)
    except Exception:
        return context.validation_definitions.add(
            gx.ValidationDefinition(name=name, data=batch_def, suite=suite)
        )

# --- raw_orders suite ---
suite_orders = get_or_add_suite(context, "raw_orders_suite")
suite_orders.expectations = []
suite_orders.add_expectation(
    gx.expectations.ExpectColumnToExist(column="order_id")
)
suite_orders.add_expectation(
    gx.expectations.ExpectColumnValuesToNotBeNull(column="order_id")
)
suite_orders.add_expectation(
    gx.expectations.ExpectColumnValuesToNotBeNull(column="customer_id")
)
suite_orders.add_expectation(
    gx.expectations.ExpectColumnValuesToBeInSet(
        column="order_status",
        value_set=["delivered", "shipped", "canceled", "unavailable",
                   "invoiced", "processing", "created", "approved"]
    )
)
suite_orders.add_expectation(
    gx.expectations.ExpectTableRowCountToBeBetween(
        min_value=90000, max_value=110000
    )
)
suite_orders.save()

# --- raw_order_items suite ---
suite_items = get_or_add_suite(context, "raw_order_items_suite")
suite_items.expectations = []
suite_items.add_expectation(
    gx.expectations.ExpectColumnValuesToNotBeNull(column="order_id")
)
suite_items.add_expectation(
    gx.expectations.ExpectColumnValuesToNotBeNull(column="price")
)
suite_items.add_expectation(
    gx.expectations.ExpectColumnValuesToBeBetween(
        column="price", min_value=0, max_value=10000
    )
)
suite_items.add_expectation(
    gx.expectations.ExpectTableRowCountToBeBetween(
        min_value=100000, max_value=130000
    )
)
suite_items.save()

# --- Data sources and batch definitions ---
ds_orders = get_or_add_datasource(context, "orders_source")
asset_orders = get_or_add_asset(ds_orders, "raw_orders")
batch_def_orders = get_or_add_batch_def(asset_orders, "orders_batch")

ds_items = get_or_add_datasource(context, "items_source")
asset_items = get_or_add_asset(ds_items, "raw_order_items")
batch_def_items = get_or_add_batch_def(asset_items, "items_batch")

# --- Validation Definitions ---
val_def_orders = get_or_add_validation_def(
    context, "orders_validation", batch_def_orders, suite_orders
)
val_def_items = get_or_add_validation_def(
    context, "items_validation", batch_def_items, suite_items
)

# --- Run ---
result_orders = val_def_orders.run(batch_parameters={"dataframe": df_orders})
result_items = val_def_items.run(batch_parameters={"dataframe": df_order_items})

# --- Print results ---
print("\n=== raw_orders validation ===")
print(f"Success: {result_orders.success}")
for r in result_orders.results:
    status = "PASS" if r.success else "FAIL"
    print(f"  {status}  {r.expectation_config.type}")

print("\n=== raw_order_items validation ===")
print(f"Success: {result_items.success}")
for r in result_items.results:
    status = "PASS" if r.success else "FAIL"
    print(f"  {status}  {r.expectation_config.type}")



