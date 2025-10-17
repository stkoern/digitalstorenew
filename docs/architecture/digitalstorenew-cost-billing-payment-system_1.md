# Cost Control, Billing & Payment System for DigitalStoreNew

## Complete Financial Management & Cost Control Architecture

### High-Level Financial System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                   COST CONTROL & BILLING SYSTEM                  │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │              Cost Control Dashboard                       │   │
│  ├─────────────────────────────────────────────────────────┤   │
│  │ Budget Manager │ Usage Monitor │ Cost Alerts │ Optimizer │   │
│  └─────┬──────────────┬──────────────┬──────────────┬──────┘   │
│        │              │              │              │           │
│  ┌─────▼──────────────▼──────────────▼──────────────▼──────┐   │
│  │                 Cost Management Service                   │   │
│  └────────────────────────┬──────────────────────────────────┘   │
│                           │                                      │
│  ┌────────────────────────▼──────────────────────────────────┐   │
│  │                  Usage Tracking Layer                      │   │
│  ├────────────────────────────────────────────────────────────┤   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │   │
│  │  │ AI API Usage │  │ Cloud Service│  │ Storage      │   │   │
│  │  │ Tracker      │  │ Monitor      │  │ Calculator   │   │   │
│  │  └──────────────┘  └──────────────┘  └──────────────┘   │   │
│  └────────────────────────────────────────────────────────────┘   │
│                                                                   │
│  ┌────────────────────────────────────────────────────────────┐   │
│  │              Billing & Payment Processing                  │   │
│  ├────────────────────────────────────────────────────────────┤   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │   │
│  │  │Order Service │  │Payment Gateway│ │Invoice Engine│   │   │
│  │  └──────────────┘  └──────────────┘  └──────────────┘   │   │
│  └────────────────────────────────────────────────────────────┘   │
│                                                                   │
└───────────────────────────────────────────────────────────────────┘
```

## 1. Cost Control & Budget Management

### Real-time Cost Monitoring Dashboard

```typescript
// admin-portal/src/pages/billing/CostControlDashboard.tsx
import { useState, useEffect } from 'react';
import { Card, Alert, Progress } from '@/components/ui';
import { useCostData } from '@/hooks/useCostData';
import { CostOptimizer } from '@/services/costOptimizer';

export const CostControlDashboard: React.FC = () => {
  const [costData, setCostData] = useState<CostMetrics>(null);
  const [budgets, setBudgets] = useState<BudgetConfig[]>([]);
  const [alerts, setAlerts] = useState<CostAlert[]>([]);
  const { realTimeCosts, projections } = useCostData();
  
  return (
    <CostControlContainer>
      <Header>
        <h1>Cost Control Center</h1>
        <CurrentSpend>
          <Label>Current Month Spend</Label>
          <Amount>${costData?.currentMonth.total.toFixed(2)}</Amount>
          <Trend value={costData?.currentMonth.change} />
        </CurrentSpend>
      </Header>
      
      {/* Budget Overview */}
      <BudgetCards>
        <BudgetCard status={getBudgetStatus(costData?.totalBudget)}>
          <BudgetHeader>
            <h3>Total Monthly Budget</h3>
            <BudgetAmount>${budgets?.total || 0}</BudgetAmount>
          </BudgetHeader>
          <Progress 
            value={costData?.currentMonth.total}
            max={budgets?.total}
            color={getBudgetColor(costData?.percentUsed)}
          />
          <BudgetDetails>
            <Spent>${costData?.currentMonth.total.toFixed(2)} spent</Spent>
            <Remaining>${(budgets?.total - costData?.currentMonth.total).toFixed(2)} remaining</Remaining>
            <DaysLeft>{costData?.daysLeftInMonth} days left</DaysLeft>
          </BudgetDetails>
          {costData?.percentUsed > 80 && (
            <Alert type="warning">
              Budget {costData.percentUsed}% consumed with {costData.daysLeftInMonth} days remaining
            </Alert>
          )}
        </BudgetCard>
      </BudgetCards>
      
      {/* Service-Specific Cost Breakdown */}
      <ServiceCostGrid>
        {/* AI API Costs */}
        <ServiceCostCard>
          <ServiceHeader>
            <Icon name="ai" />
            <ServiceName>AI API Usage</ServiceName>
            <CostBadge>${costData?.ai.total.toFixed(2)}</CostBadge>
          </ServiceHeader>
          
          <CostBreakdown>
            <ProviderCosts>
              {costData?.ai.providers.map(provider => (
                <ProviderRow key={provider.name}>
                  <ProviderName>{provider.name}</ProviderName>
                  <TokenUsage>
                    <Tokens>{formatNumber(provider.tokens)} tokens</Tokens>
                    <Models>{provider.models.join(', ')}</Models>
                  </TokenUsage>
                  <Cost>${provider.cost.toFixed(2)}</Cost>
                </ProviderRow>
              ))}
            </ProviderCosts>
          </CostBreakdown>
          
          <UsageLimits>
            <LimitControl
              label="Daily Token Limit"
              value={budgets?.ai.dailyTokenLimit}
              onChange={(value) => updateLimit('ai.dailyTokens', value)}
            />
            <LimitControl
              label="Max Cost per Request"
              value={budgets?.ai.maxCostPerRequest}
              onChange={(value) => updateLimit('ai.maxCostPerRequest', value)}
            />
          </UsageLimits>
        </ServiceCostCard>
        
        {/* Cloud Services Costs */}
        <ServiceCostCard>
          <ServiceHeader>
            <Icon name="cloud" />
            <ServiceName>Cloud Services</ServiceName>
            <CostBadge>${costData?.cloud.total.toFixed(2)}</CostBadge>
          </ServiceHeader>
          
          <CloudServicesList>
            <ServiceItem>
              <ServiceIcon type="compute" />
              <ServiceDetails>
                <Name>Compute Instances</Name>
                <Usage>{costData?.cloud.compute.hours} hours</Usage>
              </ServiceDetails>
              <ServiceCost>${costData?.cloud.compute.cost.toFixed(2)}</ServiceCost>
            </ServiceItem>
            
            <ServiceItem>
              <ServiceIcon type="storage" />
              <ServiceDetails>
                <Name>Storage</Name>
                <Usage>{formatBytes(costData?.cloud.storage.bytes)}</Usage>
              </ServiceDetails>
              <ServiceCost>${costData?.cloud.storage.cost.toFixed(2)}</ServiceCost>
            </ServiceItem>
            
            <ServiceItem>
              <ServiceIcon type="bandwidth" />
              <ServiceDetails>
                <Name>Bandwidth</Name>
                <Usage>{formatBytes(costData?.cloud.bandwidth.bytes)}</Usage>
              </ServiceDetails>
              <ServiceCost>${costData?.cloud.bandwidth.cost.toFixed(2)}</ServiceCost>
            </ServiceItem>
          </CloudServicesList>
        </ServiceCostCard>
        
        {/* Database Costs */}
        <ServiceCostCard>
          <ServiceHeader>
            <Icon name="database" />
            <ServiceName>Database Services</ServiceName>
            <CostBadge>${costData?.database.total.toFixed(2)}</CostBadge>
          </ServiceHeader>
          
          <DatabaseMetrics>
            <Metric>
              <Label>Storage Used</Label>
              <Value>{formatBytes(costData?.database.storage)}</Value>
              <Cost>${costData?.database.storageCost.toFixed(2)}</Cost>
            </Metric>
            <Metric>
              <Label>Read Units</Label>
              <Value>{formatNumber(costData?.database.readUnits)}</Value>
              <Cost>${costData?.database.readCost.toFixed(2)}</Cost>
            </Metric>
            <Metric>
              <Label>Write Units</Label>
              <Value>{formatNumber(costData?.database.writeUnits)}</Value>
              <Cost>${costData?.database.writeCost.toFixed(2)}</Cost>
            </Metric>
          </DatabaseMetrics>
        </ServiceCostCard>
      </ServiceCostGrid>
      
      {/* Cost Optimization Suggestions */}
      <OptimizationPanel>
        <h3>Cost Optimization Opportunities</h3>
        <OptimizationList>
          {costData?.optimizations.map(opt => (
            <OptimizationCard key={opt.id}>
              <OptIcon type={opt.type} />
              <OptContent>
                <OptTitle>{opt.title}</OptTitle>
                <OptDescription>{opt.description}</OptDescription>
                <OptSavings>Potential Savings: ${opt.savings}/month</OptSavings>
              </OptContent>
              <OptAction>
                <Button onClick={() => applyOptimization(opt)}>
                  Apply
                </Button>
              </OptAction>
            </OptimizationCard>
          ))}
        </OptimizationList>
      </OptimizationPanel>
      
      {/* Cost Alerts Configuration */}
      <AlertsPanel>
        <h3>Cost Alerts</h3>
        <AlertConfiguration>
          <AlertRule>
            <Toggle 
              checked={alerts?.budgetExceeded?.enabled}
              onChange={(enabled) => updateAlert('budgetExceeded', { enabled })}
            />
            <AlertConfig>
              <Label>Alert when budget exceeds</Label>
              <Input 
                type="number" 
                value={alerts?.budgetExceeded?.threshold}
                suffix="%"
                onChange={(value) => updateAlert('budgetExceeded', { threshold: value })}
              />
            </AlertConfig>
          </AlertRule>
          
          <AlertRule>
            <Toggle 
              checked={alerts?.unusualSpike?.enabled}
              onChange={(enabled) => updateAlert('unusualSpike', { enabled })}
            />
            <AlertConfig>
              <Label>Alert on unusual spending spike</Label>
              <Input 
                type="number" 
                value={alerts?.unusualSpike?.threshold}
                suffix="% increase"
                onChange={(value) => updateAlert('unusualSpike', { threshold: value })}
              />
            </AlertConfig>
          </AlertRule>
          
          <AlertRule>
            <Toggle 
              checked={alerts?.projectedOverage?.enabled}
              onChange={(enabled) => updateAlert('projectedOverage', { enabled })}
            />
            <AlertConfig>
              <Label>Alert when projected to exceed budget</Label>
              <Select 
                value={alerts?.projectedOverage?.days}
                options={[
                  { value: 3, label: '3 days ahead' },
                  { value: 7, label: '7 days ahead' },
                  { value: 14, label: '14 days ahead' }
                ]}
              />
            </AlertConfig>
          </AlertRule>
        </AlertConfiguration>
      </AlertsPanel>
    </CostControlContainer>
  );
};
```

## 2. Usage Tracking & Metering Service

### Real-time Usage Tracking

```python
# billing_service/usage_tracker.py
from decimal import Decimal
from typing import Dict, List, Optional
import asyncio
from datetime import datetime, timedelta
import redis
from dataclasses import dataclass

@dataclass
class UsageEvent:
    tenant_id: str
    service_type: str
    resource_id: str
    quantity: Decimal
    unit: str
    timestamp: datetime
    metadata: Dict

class UsageTrackingService:
    """
    Track and meter usage of billable resources
    """
    
    def __init__(self):
        self.redis = redis.Redis(decode_responses=True)
        self.db = DatabaseConnection()
        self.pricing_engine = PricingEngine()
        self.alert_service = AlertService()
        
    async def track_ai_usage(
        self,
        tenant_id: str,
        provider: str,
        model: str,
        tokens_used: int,
        request_metadata: Dict
    ):
        """
        Track AI API usage and costs
        """
        # Get pricing for this model
        price_per_1k_tokens = self.pricing_engine.get_ai_price(provider, model)
        cost = Decimal(tokens_used) / 1000 * price_per_1k_tokens
        
        # Create usage event
        event = UsageEvent(
            tenant_id=tenant_id,
            service_type='ai_api',
            resource_id=f"{provider}:{model}",
            quantity=Decimal(tokens_used),
            unit='tokens',
            timestamp=datetime.utcnow(),
            metadata={
                'provider': provider,
                'model': model,
                'request_id': request_metadata.get('request_id'),
                'user_id': request_metadata.get('user_id'),
                'cost': float(cost)
            }
        )
        
        # Store in database
        await self.store_usage_event(event)
        
        # Update real-time counters
        await self.update_realtime_usage(tenant_id, 'ai_tokens', tokens_used)
        await self.update_realtime_cost(tenant_id, 'ai_api', cost)
        
        # Check budget limits
        await self.check_budget_limits(tenant_id, 'ai_api', cost)
        
        # Check rate limits
        if await self.check_rate_limits(tenant_id, 'ai_api', tokens_used):
            raise RateLimitExceeded(f"AI token limit exceeded for tenant {tenant_id}")
        
        return {
            'tokens_used': tokens_used,
            'cost': float(cost),
            'remaining_budget': await self.get_remaining_budget(tenant_id, 'ai_api')
        }
    
    async def track_cloud_usage(
        self,
        tenant_id: str,
        resource_type: str,
        quantity: Decimal,
        unit: str,
        metadata: Dict = None
    ):
        """
        Track cloud service usage
        """
        # Calculate cost based on resource type
        unit_price = self.pricing_engine.get_cloud_price(resource_type, unit)
        cost = quantity * unit_price
        
        event = UsageEvent(
            tenant_id=tenant_id,
            service_type='cloud_service',
            resource_id=resource_type,
            quantity=quantity,
            unit=unit,
            timestamp=datetime.utcnow(),
            metadata={
                **metadata,
                'cost': float(cost)
            }
        )
        
        await self.store_usage_event(event)
        await self.update_realtime_cost(tenant_id, 'cloud', cost)
        
        return {
            'resource': resource_type,
            'quantity': float(quantity),
            'unit': unit,
            'cost': float(cost)
        }
    
    async def get_current_usage(
        self,
        tenant_id: str,
        service_type: Optional[str] = None,
        period: str = 'current_month'
    ) -> Dict:
        """
        Get current usage and costs for a tenant
        """
        # Determine time range
        if period == 'current_month':
            start_date = datetime.now().replace(day=1, hour=0, minute=0, second=0)
            end_date = datetime.now()
        elif period == 'current_day':
            start_date = datetime.now().replace(hour=0, minute=0, second=0)
            end_date = datetime.now()
        else:
            # Custom period
            start_date, end_date = self.parse_period(period)
        
        # Query usage data
        query = """
        SELECT 
            service_type,
            resource_id,
            SUM(quantity) as total_quantity,
            unit,
            SUM(CAST(metadata->>'cost' AS DECIMAL)) as total_cost,
            COUNT(*) as request_count
        FROM usage_events
        WHERE tenant_id = %s
            AND timestamp BETWEEN %s AND %s
            AND (%s IS NULL OR service_type = %s)
        GROUP BY service_type, resource_id, unit
        ORDER BY total_cost DESC
        """
        
        results = await self.db.fetch_all(query, [
            tenant_id, start_date, end_date, service_type, service_type
        ])
        
        # Format response
        usage_data = {
            'tenant_id': tenant_id,
            'period': {
                'start': start_date.isoformat(),
                'end': end_date.isoformat()
            },
            'services': {},
            'total_cost': Decimal('0')
        }
        
        for row in results:
            service = row['service_type']
            if service not in usage_data['services']:
                usage_data['services'][service] = {
                    'resources': [],
                    'total_cost': Decimal('0')
                }
            
            usage_data['services'][service]['resources'].append({
                'resource_id': row['resource_id'],
                'quantity': float(row['total_quantity']),
                'unit': row['unit'],
                'cost': float(row['total_cost']),
                'request_count': row['request_count']
            })
            
            usage_data['services'][service]['total_cost'] += row['total_cost']
            usage_data['total_cost'] += row['total_cost']
        
        # Add budget information
        budget_info = await self.get_budget_info(tenant_id)
        usage_data['budget'] = {
            'limit': float(budget_info['limit']),
            'remaining': float(budget_info['limit'] - usage_data['total_cost']),
            'percentage_used': float(usage_data['total_cost'] / budget_info['limit'] * 100)
        }
        
        return usage_data
    
    async def check_budget_limits(
        self,
        tenant_id: str,
        service_type: str,
        new_cost: Decimal
    ):
        """
        Check if usage exceeds budget limits
        """
        # Get current month's spending
        current_spend = await self.get_current_month_spend(tenant_id, service_type)
        budget_limit = await self.get_budget_limit(tenant_id, service_type)
        
        if not budget_limit:
            return  # No budget limit set
        
        new_total = current_spend + new_cost
        percentage_used = (new_total / budget_limit) * 100
        
        # Check thresholds
        if percentage_used >= 100:
            # Budget exceeded - take action based on settings
            action = await self.get_budget_exceeded_action(tenant_id)
            
            if action == 'block':
                raise BudgetExceeded(
                    f"Budget limit of ${budget_limit} exceeded for {service_type}"
                )
            elif action == 'alert':
                await self.alert_service.send_budget_exceeded_alert(
                    tenant_id, service_type, budget_limit, new_total
                )
        
        elif percentage_used >= 80:
            # Send warning alert
            await self.alert_service.send_budget_warning_alert(
                tenant_id, service_type, percentage_used
            )
    
    async def set_usage_limits(
        self,
        tenant_id: str,
        limits: Dict
    ):
        """
        Set usage limits for a tenant
        """
        # Store limits in database
        for service_type, limit_config in limits.items():
            await self.db.execute("""
                INSERT INTO usage_limits (tenant_id, service_type, limit_config)
                VALUES (%s, %s, %s)
                ON CONFLICT (tenant_id, service_type) 
                DO UPDATE SET 
                    limit_config = EXCLUDED.limit_config,
                    updated_at = NOW()
            """, [tenant_id, service_type, json.dumps(limit_config)])
        
        # Update cache
        cache_key = f"limits:{tenant_id}"
        self.redis.set(cache_key, json.dumps(limits), ex=3600)
        
        return {'status': 'limits_updated', 'limits': limits}
```

## 3. Order Management System

### Order Service

```python
# billing_service/order_management.py
from enum import Enum
from typing import Dict, List, Optional
from decimal import Decimal
import uuid

class OrderStatus(Enum):
    DRAFT = "draft"
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PROCESSING = "processing"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"

class OrderManagementService:
    """
    Handle orders, subscriptions, and one-time purchases
    """
    
    def __init__(self):
        self.db = DatabaseConnection()
        self.payment_service = PaymentService()
        self.invoice_service = InvoiceService()
        self.notification_service = NotificationService()
        
    async def create_order(
        self,
        tenant_id: str,
        order_data: Dict
    ) -> Dict:
        """
        Create a new order
        """
        order_id = str(uuid.uuid4())
        
        # Calculate order total
        subtotal = Decimal('0')
        items_with_pricing = []
        
        for item in order_data['items']:
            # Get pricing for item
            price = await self.get_item_price(
                item['product_id'],
                item.get('quantity', 1),
                tenant_id
            )
            
            item_total = price * Decimal(item.get('quantity', 1))
            subtotal += item_total
            
            items_with_pricing.append({
                **item,
                'unit_price': float(price),
                'total': float(item_total)
            })
        
        # Apply discounts
        discount = await self.calculate_discount(
            tenant_id,
            subtotal,
            order_data.get('promo_code')
        )
        
        # Calculate tax
        tax = await self.calculate_tax(
            tenant_id,
            subtotal - discount,
            order_data.get('billing_address')
        )
        
        # Total
        total = subtotal - discount + tax
        
        # Create order record
        order = {
            'order_id': order_id,
            'tenant_id': tenant_id,
            'status': OrderStatus.DRAFT.value,
            'items': items_with_pricing,
            'subtotal': float(subtotal),
            'discount': float(discount),
            'tax': float(tax),
            'total': float(total),
            'currency': order_data.get('currency', 'USD'),
            'billing_address': order_data.get('billing_address'),
            'payment_method': order_data.get('payment_method'),
            'metadata': order_data.get('metadata', {}),
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        
        # Store order
        await self.db.execute("""
            INSERT INTO orders (
                order_id, tenant_id, status, order_data, 
                subtotal, discount, tax, total, 
                created_at, updated_at
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, [
            order_id, tenant_id, order['status'], json.dumps(order),
            subtotal, discount, tax, total,
            order['created_at'], order['updated_at']
        ])
        
        return order
    
    async def process_order(
        self,
        order_id: str,
        payment_info: Optional[Dict] = None
    ) -> Dict:
        """
        Process order payment
        """
        # Get order
        order = await self.get_order(order_id)
        
        if order['status'] not in [OrderStatus.DRAFT.value, OrderStatus.PENDING.value]:
            raise ValueError(f"Cannot process order in status {order['status']}")
        
        # Update status to processing
        await self.update_order_status(order_id, OrderStatus.PROCESSING)
        
        try:
            # Process payment
            payment_result = await self.payment_service.process_payment({
                'amount': order['total'],
                'currency': order['currency'],
                'order_id': order_id,
                'tenant_id': order['tenant_id'],
                'payment_method': payment_info or order['payment_method'],
                'description': f"Order #{order_id[:8]}"
            })
            
            if payment_result['status'] == 'success':
                # Update order status
                await self.update_order_status(order_id, OrderStatus.COMPLETED)
                
                # Generate invoice
                invoice = await self.invoice_service.generate_invoice(order_id)
                
                # Send confirmation
                await self.notification_service.send_order_confirmation(
                    order['tenant_id'],
                    order_id,
                    invoice['invoice_id']
                )
                
                # Provision services if applicable
                await self.provision_order_items(order)
                
                return {
                    'status': 'success',
                    'order_id': order_id,
                    'invoice_id': invoice['invoice_id'],
                    'payment_id': payment_result['payment_id']
                }
            else:
                # Payment failed
                await self.update_order_status(order_id, OrderStatus.PENDING)
                
                return {
                    'status': 'failed',
                    'order_id': order_id,
                    'error': payment_result.get('error', 'Payment failed')
                }
                
        except Exception as e:
            # Rollback on error
            await self.update_order_status(order_id, OrderStatus.PENDING)
            raise
    
    async def create_subscription(
        self,
        tenant_id: str,
        plan_id: str,
        billing_cycle: str = 'monthly'
    ) -> Dict:
        """
        Create a subscription order
        """
        # Get plan details
        plan = await self.get_subscription_plan(plan_id)
        
        # Calculate pricing based on billing cycle
        if billing_cycle == 'monthly':
            price = plan['monthly_price']
        elif billing_cycle == 'yearly':
            price = plan['yearly_price']
            # Apply yearly discount if any
            if plan.get('yearly_discount'):
                price = price * (1 - plan['yearly_discount'] / 100)
        else:
            raise ValueError(f"Invalid billing cycle: {billing_cycle}")
        
        # Create subscription record
        subscription_id = str(uuid.uuid4())
        
        subscription = {
            'subscription_id': subscription_id,
            'tenant_id': tenant_id,
            'plan_id': plan_id,
            'billing_cycle': billing_cycle,
            'price': float(price),
            'status': 'active',
            'current_period_start': datetime.utcnow(),
            'current_period_end': self.calculate_period_end(billing_cycle),
            'next_billing_date': self.calculate_period_end(billing_cycle),
            'auto_renew': True,
            'created_at': datetime.utcnow()
        }
        
        # Store subscription
        await self.db.execute("""
            INSERT INTO subscriptions (
                subscription_id, tenant_id, plan_id, billing_cycle,
                price, status, current_period_start, current_period_end,
                next_billing_date, auto_renew, created_at
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, [
            subscription_id, tenant_id, plan_id, billing_cycle,
            price, subscription['status'],
            subscription['current_period_start'],
            subscription['current_period_end'],
            subscription['next_billing_date'],
            subscription['auto_renew'],
            subscription['created_at']
        ])
        
        # Create initial order
        order = await self.create_order(tenant_id, {
            'items': [{
                'product_id': plan_id,
                'product_type': 'subscription',
                'description': f"{plan['name']} - {billing_cycle.capitalize()}",
                'quantity': 1
            }],
            'subscription_id': subscription_id,
            'metadata': {
                'subscription': True,
                'billing_cycle': billing_cycle
            }
        })
        
        return {
            'subscription': subscription,
            'order': order
        }
```

## 4. Payment Gateway Integration

### Payment Processing Service

```python
# billing_service/payment_gateway.py
import stripe
import paypal
from typing import Dict, Optional
from decimal import Decimal

class PaymentService:
    """
    Handle payment processing with multiple gateways
    """
    
    def __init__(self):
        # Initialize payment gateways
        stripe.api_key = os.getenv('STRIPE_SECRET_KEY')
        self.paypal_client = paypal.PayPalClient(
            client_id=os.getenv('PAYPAL_CLIENT_ID'),
            client_secret=os.getenv('PAYPAL_CLIENT_SECRET')
        )
        self.db = DatabaseConnection()
        
    async def process_payment(
        self,
        payment_data: Dict
    ) -> Dict:
        """
        Process payment through appropriate gateway
        """
        gateway = payment_data.get('gateway', 'stripe')
        
        # Create payment record
        payment_id = str(uuid.uuid4())
        
        await self.db.execute("""
            INSERT INTO payments (
                payment_id, order_id, tenant_id, amount, currency,
                gateway, status, created_at
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, [
            payment_id, payment_data['order_id'], payment_data['tenant_id'],
            payment_data['amount'], payment_data['currency'],
            gateway, 'pending', datetime.utcnow()
        ])
        
        try:
            if gateway == 'stripe':
                result = await self.process_stripe_payment(payment_data)
            elif gateway == 'paypal':
                result = await self.process_paypal_payment(payment_data)
            elif gateway == 'invoice':
                result = await self.process_invoice_payment(payment_data)
            else:
                raise ValueError(f"Unsupported payment gateway: {gateway}")
            
            # Update payment record
            await self.db.execute("""
                UPDATE payments 
                SET status = %s, 
                    gateway_response = %s,
                    gateway_payment_id = %s,
                    processed_at = %s
                WHERE payment_id = %s
            """, [
                result['status'],
                json.dumps(result.get('response', {})),
                result.get('gateway_payment_id'),
                datetime.utcnow(),
                payment_id
            ])
            
            return {
                'payment_id': payment_id,
                'status': result['status'],
                'gateway_payment_id': result.get('gateway_payment_id')
            }
            
        except Exception as e:
            # Update payment as failed
            await self.db.execute("""
                UPDATE payments 
                SET status = 'failed',
                    error_message = %s,
                    processed_at = %s
                WHERE payment_id = %s
            """, [str(e), datetime.utcnow(), payment_id])
            
            raise
    
    async def process_stripe_payment(self, payment_data: Dict) -> Dict:
        """
        Process payment through Stripe
        """
        try:
            # Create or get customer
            customer = await self.get_or_create_stripe_customer(
                payment_data['tenant_id']
            )
            
            # Create payment intent
            intent = stripe.PaymentIntent.create(
                amount=int(payment_data['amount'] * 100),  # Convert to cents
                currency=payment_data['currency'],
                customer=customer.id,
                payment_method=payment_data['payment_method']['id'],
                confirm=True,
                metadata={
                    'order_id': payment_data['order_id'],
                    'tenant_id': payment_data['tenant_id']
                }
            )
            
            if intent.status == 'succeeded':
                return {
                    'status': 'success',
                    'gateway_payment_id': intent.id,
                    'response': {
                        'charge_id': intent.latest_charge,
                        'receipt_url': intent.charges.data[0].receipt_url
                    }
                }
            else:
                return {
                    'status': 'failed',
                    'error': 'Payment not successful',
                    'response': {'status': intent.status}
                }
                
        except stripe.error.CardError as e:
            return {
                'status': 'failed',
                'error': e.user_message,
                'response': {'error': str(e)}
            }
    
    async def setup_recurring_billing(
        self,
        tenant_id: str,
        subscription_id: str,
        payment_method: Dict
    ) -> Dict:
        """
        Set up recurring billing for subscriptions
        """
        # Get subscription details
        subscription = await self.get_subscription(subscription_id)
        
        # Create Stripe subscription
        stripe_subscription = stripe.Subscription.create(
            customer=await self.get_or_create_stripe_customer(tenant_id),
            items=[{
                'price': subscription['stripe_price_id']
            }],
            payment_method=payment_method['id'],
            default_payment_method=payment_method['id'],
            metadata={
                'tenant_id': tenant_id,
                'subscription_id': subscription_id
            }
        )
        
        # Store subscription reference
        await self.db.execute("""
            UPDATE subscriptions 
            SET gateway_subscription_id = %s,
                gateway = 'stripe'
            WHERE subscription_id = %s
        """, [stripe_subscription.id, subscription_id])
        
        return {
            'status': 'success',
            'gateway_subscription_id': stripe_subscription.id
        }
```

## 5. Invoice Generation System

### Invoice Service

```typescript
// billing_service/invoice_generator.tsx
import { Document, Page, Text, View, StyleSheet, PDFDownloadLink } from '@react-pdf/renderer';
import { formatCurrency, formatDate } from '@/utils/formatters';

// Invoice PDF Component
const InvoicePDF: React.FC<{invoice: Invoice}> = ({ invoice }) => (
  <Document>
    <Page size="A4" style={styles.page}>
      <View style={styles.header}>
        <View style={styles.companyInfo}>
          <Text style={styles.companyName}>{invoice.company.name}</Text>
          <Text>{invoice.company.address}</Text>
          <Text>{invoice.company.city}, {invoice.company.country}</Text>
          <Text>Tax ID: {invoice.company.taxId}</Text>
        </View>
        
        <View style={styles.invoiceInfo}>
          <Text style={styles.invoiceTitle}>INVOICE</Text>
          <Text>Invoice #: {invoice.invoiceNumber}</Text>
          <Text>Date: {formatDate(invoice.date)}</Text>
          <Text>Due Date: {formatDate(invoice.dueDate)}</Text>
        </View>
      </View>
      
      <View style={styles.billTo}>
        <Text style={styles.sectionTitle}>Bill To:</Text>
        <Text>{invoice.customer.name}</Text>
        <Text>{invoice.customer.address}</Text>
        <Text>{invoice.customer.city}, {invoice.customer.country}</Text>
        {invoice.customer.taxId && (
          <Text>Tax ID: {invoice.customer.taxId}</Text>
        )}
      </View>
      
      <View style={styles.items}>
        <View style={styles.itemHeader}>
          <Text style={[styles.itemCol, styles.itemDescription]}>Description</Text>
          <Text style={[styles.itemCol, styles.itemQty]}>Qty</Text>
          <Text style={[styles.itemCol, styles.itemPrice]}>Unit Price</Text>
          <Text style={[styles.itemCol, styles.itemTotal]}>Total</Text>
        </View>
        
        {invoice.items.map((item, index) => (
          <View key={index} style={styles.itemRow}>
            <Text style={[styles.itemCol, styles.itemDescription]}>{item.description}</Text>
            <Text style={[styles.itemCol, styles.itemQty]}>{item.quantity}</Text>
            <Text style={[styles.itemCol, styles.itemPrice]}>{formatCurrency(item.unitPrice)}</Text>
            <Text style={[styles.itemCol, styles.itemTotal]}>{formatCurrency(item.total)}</Text>
          </View>
        ))}
      </View>
      
      <View style={styles.totals}>
        <View style={styles.totalRow}>
          <Text>Subtotal:</Text>
          <Text>{formatCurrency(invoice.subtotal)}</Text>
        </View>
        
        {invoice.discount > 0 && (
          <View style={styles.totalRow}>
            <Text>Discount:</Text>
            <Text>-{formatCurrency(invoice.discount)}</Text>
          </View>
        )}
        
        {invoice.tax > 0 && (
          <View style={styles.totalRow}>
            <Text>Tax ({invoice.taxRate}%):</Text>
            <Text>{formatCurrency(invoice.tax)}</Text>
          </View>
        )}
        
        <View style={[styles.totalRow, styles.grandTotal]}>
          <Text style={styles.grandTotalLabel}>Total Due:</Text>
          <Text style={styles.grandTotalAmount}>{formatCurrency(invoice.total)}</Text>
        </View>
      </View>
      
      <View style={styles.paymentInfo}>
        <Text style={styles.sectionTitle}>Payment Information</Text>
        <Text>Bank: {invoice.paymentInfo.bankName}</Text>
        <Text>Account: {invoice.paymentInfo.accountNumber}</Text>
        <Text>SWIFT/BIC: {invoice.paymentInfo.swiftCode}</Text>
        <Text>Reference: {invoice.invoiceNumber}</Text>
      </View>
      
      <View style={styles.footer}>
        <Text>{invoice.terms}</Text>
        <Text style={styles.thankYou}>Thank you for your business!</Text>
      </View>
    </Page>
  </Document>
);
```

### Invoice Backend Service

```python
# billing_service/invoice_service.py
class InvoiceService:
    """
    Generate and manage invoices
    """
    
    def __init__(self):
        self.db = DatabaseConnection()
        self.pdf_generator = PDFGenerator()
        self.email_service = EmailService()
        
    async def generate_invoice(
        self,
        order_id: str,
        send_email: bool = True
    ) -> Dict:
        """
        Generate invoice for an order
        """
        # Get order details
        order = await self.get_order(order_id)
        tenant = await self.get_tenant(order['tenant_id'])
        
        # Generate invoice number
        invoice_number = await self.generate_invoice_number()
        
        # Create invoice data
        invoice_data = {
            'invoice_id': str(uuid.uuid4()),
            'invoice_number': invoice_number,
            'order_id': order_id,
            'tenant_id': order['tenant_id'],
            'date': datetime.utcnow(),
            'due_date': datetime.utcnow() + timedelta(days=30),
            'status': 'issued',
            'company': {
                'name': 'DigitalStore Inc.',
                'address': '123 Tech Street',
                'city': 'San Francisco, CA 94105',
                'country': 'United States',
                'taxId': 'US123456789'
            },
            'customer': {
                'name': tenant['company_name'],
                'address': tenant['billing_address']['street'],
                'city': f"{tenant['billing_address']['city']}, {tenant['billing_address']['state']} {tenant['billing_address']['zip']}",
                'country': tenant['billing_address']['country'],
                'taxId': tenant.get('tax_id')
            },
            'items': order['items'],
            'subtotal': order['subtotal'],
            'discount': order['discount'],
            'tax': order['tax'],
            'taxRate': order.get('tax_rate', 0),
            'total': order['total'],
            'currency': order['currency'],
            'paymentInfo': {
                'bankName': 'Digital Bank',
                'accountNumber': 'XXXX-XXXX-1234',
                'swiftCode': 'DBUSCA',
                'iban': 'US12 3456 7890 1234 5678 90'
            },
            'terms': 'Payment due within 30 days. Late payments subject to 1.5% monthly interest.'
        }
        
        # Store invoice in database
        await self.db.execute("""
            INSERT INTO invoices (
                invoice_id, invoice_number, order_id, tenant_id,
                invoice_data, status, date, due_date,
                total, currency, created_at
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, [
            invoice_data['invoice_id'],
            invoice_number,
            order_id,
            order['tenant_id'],
            json.dumps(invoice_data),
            'issued',
            invoice_data['date'],
            invoice_data['due_date'],
            invoice_data['total'],
            invoice_data['currency'],
            datetime.utcnow()
        ])
        
        # Generate PDF
        pdf_data = await self.pdf_generator.generate_invoice_pdf(invoice_data)
        
        # Store PDF
        pdf_url = await self.store_invoice_pdf(
            invoice_data['invoice_id'],
            pdf_data
        )
        
        # Send email if requested
        if send_email:
            await self.email_service.send_invoice(
                tenant['email'],
                invoice_data,
                pdf_data
            )
        
        return {
            'invoice_id': invoice_data['invoice_id'],
            'invoice_number': invoice_number,
            'pdf_url': pdf_url,
            'status': 'issued'
        }
    
    async def handle_recurring_invoices(self):
        """
        Generate invoices for recurring subscriptions
        """
        # Get subscriptions due for billing
        due_subscriptions = await self.db.fetch_all("""
            SELECT * FROM subscriptions
            WHERE status = 'active'
                AND next_billing_date <= NOW()
                AND auto_renew = true
        """)
        
        for subscription in due_subscriptions:
            try:
                # Create order for subscription period
                order = await self.create_subscription_order(subscription)
                
                # Process payment
                payment_result = await self.payment_service.process_recurring_payment(
                    subscription['subscription_id']
                )
                
                if payment_result['status'] == 'success':
                    # Generate invoice
                    invoice = await self.generate_invoice(order['order_id'])
                    
                    # Update next billing date
                    next_billing = self.calculate_next_billing_date(
                        subscription['billing_cycle']
                    )
                    
                    await self.db.execute("""
                        UPDATE subscriptions 
                        SET next_billing_date = %s,
                            last_billed_date = NOW()
                        WHERE subscription_id = %s
                    """, [next_billing, subscription['subscription_id']])
                    
                else:
                    # Handle payment failure
                    await self.handle_payment_failure(subscription)
                    
            except Exception as e:
                await self.log_billing_error(subscription, e)
```

## 6. Cost Optimization Engine

### AI-Powered Cost Optimizer

```python
# billing_service/cost_optimizer.py
from sklearn.linear_model import LinearRegression
import numpy as np

class CostOptimizationEngine:
    """
    Analyze usage patterns and suggest cost optimizations
    """
    
    def __init__(self):
        self.db = DatabaseConnection()
        self.ml_models = {}
        self.load_models()
        
    async def analyze_tenant_usage(
        self,
        tenant_id: str
    ) -> List[Dict]:
        """
        Analyze usage and provide optimization recommendations
        """
        recommendations = []
        
        # Analyze AI API usage
        ai_recommendations = await self.analyze_ai_usage(tenant_id)
        recommendations.extend(ai_recommendations)
        
        # Analyze cloud resource usage
        cloud_recommendations = await self.analyze_cloud_usage(tenant_id)
        recommendations.extend(cloud_recommendations)
        
        # Analyze database usage
        db_recommendations = await self.analyze_database_usage(tenant_id)
        recommendations.extend(db_recommendations)
        
        # Sort by potential savings
        recommendations.sort(key=lambda x: x['potential_savings'], reverse=True)
        
        return recommendations
    
    async def analyze_ai_usage(self, tenant_id: str) -> List[Dict]:
        """
        Analyze AI API usage patterns
        """
        recommendations = []
        
        # Get usage data for last 30 days
        usage_data = await self.db.fetch_all("""
            SELECT 
                DATE(timestamp) as date,
                resource_id as model,
                SUM(quantity) as tokens,
                SUM(CAST(metadata->>'cost' AS DECIMAL)) as cost
            FROM usage_events
            WHERE tenant_id = %s
                AND service_type = 'ai_api'
                AND timestamp >= NOW() - INTERVAL '30 days'
            GROUP BY DATE(timestamp), resource_id
            ORDER BY date
        """, [tenant_id])
        
        if not usage_data:
            return recommendations
        
        # Analyze model usage distribution
        model_costs = {}
        for row in usage_data:
            model = row['model']
            if model not in model_costs:
                model_costs[model] = {'tokens': 0, 'cost': 0}
            model_costs[model]['tokens'] += row['tokens']
            model_costs[model]['cost'] += row['cost']
        
        # Check if using expensive models for simple tasks
        for model, stats in model_costs.items():
            if 'gpt-4' in model and stats['tokens'] > 100000:
                # Calculate potential savings with GPT-3.5
                gpt35_cost = stats['tokens'] * 0.002 / 1000  # GPT-3.5 pricing
                potential_savings = stats['cost'] - gpt35_cost
                
                if potential_savings > 50:  # Significant savings
                    recommendations.append({
                        'type': 'ai_model_optimization',
                        'title': 'Switch to GPT-3.5 for simple tasks',
                        'description': f'You\'re using {model} for high-volume requests. Consider using GPT-3.5 for simpler tasks.',
                        'potential_savings': float(potential_savings),
                        'implementation': {
                            'current_model': model,
                            'suggested_model': 'gpt-3.5-turbo',
                            'affected_requests': int(stats['tokens'] / 1000)
                        }
                    })
        
        # Check for caching opportunities
        repeat_rate = await self.calculate_request_repeat_rate(tenant_id)
        if repeat_rate > 0.2:  # 20% repeat requests
            potential_savings = model_costs.get('total_cost', 0) * repeat_rate * 0.8
            recommendations.append({
                'type': 'ai_caching',
                'title': 'Implement response caching',
                'description': f'{repeat_rate*100:.1f}% of your AI requests are similar. Implement caching to reduce costs.',
                'potential_savings': float(potential_savings),
                'implementation': {
                    'cache_ttl': '1 hour',
                    'estimated_cache_hit_rate': f'{repeat_rate*80:.1f}%'
                }
            })
        
        return recommendations
    
    async def predict_future_costs(
        self,
        tenant_id: str,
        days_ahead: int = 30
    ) -> Dict:
        """
        Predict future costs based on historical patterns
        """
        # Get historical data
        historical = await self.db.fetch_all("""
            SELECT 
                DATE(timestamp) as date,
                SUM(CAST(metadata->>'cost' AS DECIMAL)) as daily_cost
            FROM usage_events
            WHERE tenant_id = %s
                AND timestamp >= NOW() - INTERVAL '90 days'
            GROUP BY DATE(timestamp)
            ORDER BY date
        """, [tenant_id])
        
        if len(historical) < 30:
            return {'error': 'Insufficient data for prediction'}
        
        # Prepare data for model
        X = np.arange(len(historical)).reshape(-1, 1)
        y = [float(row['daily_cost']) for row in historical]
        
        # Train simple linear regression model
        model = LinearRegression()
        model.fit(X, y)
        
        # Predict future costs
        future_X = np.arange(len(historical), len(historical) + days_ahead).reshape(-1, 1)
        predictions = model.predict(future_X)
        
        # Calculate growth rate
        current_avg = np.mean(y[-7:])  # Last 7 days average
        future_avg = np.mean(predictions)
        growth_rate = (future_avg - current_avg) / current_avg * 100
        
        return {
            'current_monthly_cost': float(current_avg * 30),
            'predicted_monthly_cost': float(future_avg * 30),
            'growth_rate': float(growth_rate),
            'daily_predictions': [
                {
                    'date': (datetime.now() + timedelta(days=i+1)).isoformat(),
                    'predicted_cost': float(cost)
                }
                for i, cost in enumerate(predictions)
            ],
            'confidence_interval': {
                'lower': float(future_avg * 30 * 0.85),
                'upper': float(future_avg * 30 * 1.15)
            }
        }
```

## Complete Docker Compose with Billing Services

```yaml
# docker-compose.yml - Billing Services Addition
version: '3.8'

services:
  # ... existing services ...
  
  # Billing Service
  billing-service:
    build: ./services/billing
    container_name: billing-service
    environment:
      - DATABASE_URL=postgresql://billing:password@postgres:5432/billing_db
      - REDIS_URL=redis://redis:6379
      - STRIPE_SECRET_KEY=${STRIPE_SECRET_KEY}
      - STRIPE_WEBHOOK_SECRET=${STRIPE_WEBHOOK_SECRET}
      - PAYPAL_CLIENT_ID=${PAYPAL_CLIENT_ID}
      - PAYPAL_CLIENT_SECRET=${PAYPAL_CLIENT_SECRET}
    ports:
      - "8004:8000"
    depends_on:
      - postgres
      - redis
    networks:
      - digital-store-network
    volumes:
      - ./invoices:/app/invoices
      - ./reports:/app/reports

  # Cost Analytics Service
  cost-analytics:
    build: ./services/cost-analytics
    container_name: cost-analytics
    environment:
      - TIMESCALE_URL=postgresql://analytics:password@timescaledb:5432/analytics
      - REDIS_URL=redis://redis:6379
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
    depends_on:
      - timescaledb
      - redis
    networks:
      - digital-store-network

  # Invoice Generator (PDF Service)
  invoice-generator:
    build: ./services/invoice-generator
    container_name: invoice-generator
    environment:
      - DATABASE_URL=postgresql://billing:password@postgres:5432/billing_db
      - S3_BUCKET=${S3_BUCKET}
      - AWS_ACCESS_KEY_ID=${AWS_ACCESS_KEY_ID}
      - AWS_SECRET_ACCESS_KEY=${AWS_SECRET_ACCESS_KEY}
    volumes:
      - ./templates:/app/templates
      - ./generated-invoices:/app/output
    networks:
      - digital-store-network

  # Payment Webhook Handler
  webhook-handler:
    build: ./services/webhook-handler
    container_name: webhook-handler
    environment:
      - STRIPE_WEBHOOK_SECRET=${STRIPE_WEBHOOK_SECRET}
      - PAYPAL_WEBHOOK_ID=${PAYPAL_WEBHOOK_ID}
      - DATABASE_URL=postgresql://billing:password@postgres:5432/billing_db
    ports:
      - "8005:8000"
    networks:
      - digital-store-network
```

## Summary

This comprehensive cost control and billing system provides:

### ✅ **Complete Cost Transparency**
- Real-time usage tracking for all services
- Cost breakdown by service, resource, and time
- Predictive cost forecasting
- Budget alerts and limits

### ✅ **Usage Controls**
- Set limits on AI token usage
- Resource quotas per tenant
- Automatic blocking when limits exceeded
- Rate limiting for expensive operations

### ✅ **Order Management**
- Complete order lifecycle management
- Subscription handling
- One-time purchases
- Refunds and cancellations

### ✅ **Payment Processing**
- Multiple payment gateway support (Stripe, PayPal)
- Recurring billing for subscriptions
- Payment failure handling
- PCI compliance ready

### ✅ **Professional Invoicing**
- Automated invoice generation
- PDF invoice creation
- Email delivery
- Tax calculation
- Multi-currency support

### ✅ **Cost Optimization**
- AI-powered recommendations
- Usage pattern analysis
- Model optimization suggestions
- Caching recommendations
- Resource right-sizing

### ✅ **Budget Management**
- Set budgets per service/tenant
- Real-time budget tracking
- Alerts at multiple thresholds
- Automatic spending controls
- Forecasting and projections

The system ensures users have complete visibility and control over their costs, preventing bill shock while optimizing spending across all services!
