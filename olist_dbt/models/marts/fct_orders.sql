with orders as (
    select * from {{ ref('stg_orders') }}
),

customers as (
    select * from {{ ref('stg_customers') }}
),

-- Aggregate to one row per order
order_items_agg as (
    select
        order_id,
        count(order_item_id)            as item_count,
        sum(price)                      as items_revenue,
        sum(freight_value)              as freight_revenue,
        sum(price + freight_value)      as total_revenue
    from {{ ref('stg_order_items') }}
    group by order_id
),

-- Aggregate payments to one row per order
order_payments_agg as (
    select
        order_id,
        sum(payment_value)              as payment_total,
        count(payment_sequential)       as payment_installments
    from {{ ref('stg_order_payments') }}
    group by order_id
),

-- Average review score per order (can have multiple reviews)
order_reviews_agg as (
    select
        order_id,
        round(avg(review_score), 2)     as avg_review_score
    from {{ ref('stg_order_reviews') }}
    group by order_id
)

select
    orders.order_id,
    orders.customer_id,
    orders.order_status,
    orders.purchased_at,
    orders.approved_at,
    orders.delivered_to_carrier_at,
    orders.delivered_to_customer_at,
    orders.estimated_delivery_at,

    -- Delivery metrics
    datediff('day',
        orders.purchased_at,
        orders.delivered_to_customer_at
    )                                   as actual_delivery_days,

    datediff('day',
        orders.purchased_at,
        orders.estimated_delivery_at
    )                                   as estimated_delivery_days,

    -- Customer location
    customers.customer_city,
    customers.customer_state,

    -- Order metrics
    order_items_agg.item_count,
    order_items_agg.items_revenue,
    order_items_agg.freight_revenue,
    order_items_agg.total_revenue,

    -- Payment metrics
    order_payments_agg.payment_total,
    order_payments_agg.payment_installments,

    -- Review
    order_reviews_agg.avg_review_score

from orders
left join customers          using (customer_id)
left join order_items_agg    using (order_id)
left join order_payments_agg using (order_id)
left join order_reviews_agg  using (order_id)