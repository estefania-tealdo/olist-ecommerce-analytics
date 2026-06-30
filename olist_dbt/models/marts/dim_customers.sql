with customers as (
    select * from {{ ref('stg_customers') }}
),

orders as (
    select
        customer_id,
        count(order_id)                                    as total_orders,
        min(purchased_at)                                  as first_order_at,
        max(purchased_at)                                  as last_order_at
    from {{ ref('stg_orders') }}
    group by customer_id
)

select
    customers.customer_id,
    customers.customer_unique_id,
    customers.customer_city,
    customers.customer_state,
    customers.customer_zip_code_prefix,
    orders.total_orders,
    orders.first_order_at,
    orders.last_order_at
from customers
left join orders using (customer_id)