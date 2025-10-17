# Reporting & Analytics System for DigitalStoreNew Admin Portal

## Complete Data-Driven Decision Support System

### High-Level Analytics Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                   REPORTING & ANALYTICS SYSTEM                   │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │              Analytics Dashboard Components               │   │
│  ├─────────────────────────────────────────────────────────┤   │
│  │ Executive │ Operations │ User Analytics │ Financial │ SLA │   │
│  └─────┬──────────┬─────────────┬──────────────┬────────┬──┘   │
│        │          │             │              │        │       │
│  ┌─────▼──────────▼─────────────▼──────────────▼────────▼──┐   │
│  │                  Analytics API Gateway                    │   │
│  └────────────────────────┬──────────────────────────────────┘   │
│                           │                                      │
│  ┌────────────────────────▼──────────────────────────────────┐   │
│  │                 Analytics Processing Layer                 │   │
│  ├────────────────────────────────────────────────────────────┤   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │   │
│  │  │ Real-time    │  │ Batch        │  │ Predictive   │   │   │
│  │  │ Analytics    │  │ Processing   │  │ Analytics    │   │   │
│  │  └──────────────┘  └──────────────┘  └──────────────┘   │   │
│  └────────────────────────────────────────────────────────────┘   │
│                                                                   │
└───────────────────────────────────────────────────────────────────┘
                           │
          ┌────────────────▼────────────────────┐
          │          Data Collection Layer       │
          ├──────────────────────────────────────┤
          │ • Application Metrics                │
          │ • User Behavior Tracking             │
          │ • System Performance Logs            │
          │ • Business Events                     │
          │ • Error & Exception Tracking         │
          └─────────────────────────────────────┘
                           │
          ┌────────────────▼────────────────────┐
          │         Data Storage Layer           │
          ├──────────────────────────────────────┤
          │ • TimescaleDB (Time-series)          │
          │ • PostgreSQL (Relational)            │
          │ • Redis (Real-time cache)            │
          │ • S3/MinIO (Data Lake)               │
          └─────────────────────────────────────┘
```

## 1. Executive Dashboard

### Real-time KPI Dashboard Component

```typescript
// admin-portal/src/pages/analytics/ExecutiveDashboard.tsx
import { useState, useEffect } from 'react';
import { Card, Grid, Chart, Metric } from '@/components/analytics';
import { useWebSocket } from '@/hooks/useWebSocket';
import { DateRangePicker } from '@/components/common';

export const ExecutiveDashboard: React.FC = () => {
  const [kpis, setKpis] = useState<KPIMetrics>(null);
  const [dateRange, setDateRange] = useState({ start: 'now-7d', end: 'now' });
  const ws = useWebSocket('/ws/analytics/realtime');
  
  // Real-time updates
  useEffect(() => {
    ws.on('kpi-update', (data) => {
      setKpis(prev => ({ ...prev, ...data }));
    });
  }, [ws]);
  
  return (
    <DashboardLayout>
      {/* Header with Date Range Selection */}
      <DashboardHeader>
        <h1>Executive Analytics Dashboard</h1>
        <DateRangePicker
          value={dateRange}
          onChange={setDateRange}
          presets={['today', '7d', '30d', 'quarter', 'year']}
        />
        <ExportButton formats={['pdf', 'excel', 'csv']} />
      </DashboardHeader>
      
      {/* Primary KPIs */}
      <KPIGrid>
        <KPICard
          title="Total Revenue"
          value={formatCurrency(kpis?.revenue.total)}
          change={kpis?.revenue.change}
          trend={kpis?.revenue.trend}
          sparkline={kpis?.revenue.history}
          onClick={() => drillDown('revenue')}
        />
        
        <KPICard
          title="Active Users"
          value={formatNumber(kpis?.users.active)}
          change={kpis?.users.change}
          subtitle={`${kpis?.users.new} new this period`}
          sparkline={kpis?.users.history}
        />
        
        <KPICard
          title="System Uptime"
          value={`${kpis?.uptime.percentage}%`}
          status={kpis?.uptime.percentage > 99.9 ? 'success' : 'warning'}
          subtitle={`${kpis?.uptime.incidents} incidents`}
        />
        
        <KPICard
          title="API Performance"
          value={`${kpis?.api.avgResponseTime}ms`}
          change={kpis?.api.change}
          subtitle={`${formatNumber(kpis?.api.requestsPerSecond)} req/s`}
        />
      </KPIGrid>
      
      {/* Detailed Analytics Sections */}
      <AnalyticsPanels>
        {/* User Growth & Engagement */}
        <Panel title="User Growth & Engagement" collapsible>
          <Chart
            type="area"
            data={kpis?.userGrowth}
            config={{
              xAxis: 'date',
              yAxis: ['newUsers', 'activeUsers', 'churned'],
              colors: ['#10b981', '#3b82f6', '#ef4444'],
              stacked: false,
              showLegend: true
            }}
          />
          <MetricsRow>
            <Metric label="DAU/MAU Ratio" value={`${kpis?.engagement.dauMau}%`} />
            <Metric label="Avg Session Duration" value={kpis?.engagement.avgSession} />
            <Metric label="Retention Rate" value={`${kpis?.engagement.retention}%`} />
          </MetricsRow>
        </Panel>
        
        {/* Revenue Analytics */}
        <Panel title="Revenue Analytics" collapsible>
          <Grid cols={2}>
            <Chart
              type="line"
              title="Revenue Trend"
              data={kpis?.revenue.daily}
              config={{
                xAxis: 'date',
                yAxis: 'revenue',
                showArea: true,
                gradient: true
              }}
            />
            
            <Chart
              type="donut"
              title="Revenue by Plan"
              data={kpis?.revenue.byPlan}
              config={{
                innerRadius: 60,
                showPercentage: true
              }}
            />
          </Grid>
          
          <RevenueTable>
            <thead>
              <tr>
                <th>Tenant</th>
                <th>Plan</th>
                <th>MRR</th>
                <th>Usage</th>
                <th>Growth</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {kpis?.revenue.topTenants.map(tenant => (
                <tr key={tenant.id}>
                  <td>{tenant.name}</td>
                  <td><PlanBadge>{tenant.plan}</PlanBadge></td>
                  <td>{formatCurrency(tenant.mrr)}</td>
                  <td>{tenant.usage}%</td>
                  <td><Trend value={tenant.growth} /></td>
                  <td>
                    <Button size="small" onClick={() => viewTenantDetails(tenant)}>
                      Details
                    </Button>
                  </td>
                </tr>
              ))}
            </tbody>
          </RevenueTable>
        </Panel>
        
        {/* Service Health Overview */}
        <Panel title="Service Health & Performance">
          <ServiceHealthMap>
            {kpis?.services.map(service => (
              <ServiceTile
                key={service.id}
                name={service.name}
                status={service.status}
                uptime={service.uptime}
                responseTime={service.responseTime}
                errorRate={service.errorRate}
                onClick={() => viewServiceDetails(service)}
              />
            ))}
          </ServiceHealthMap>
        </Panel>
      </AnalyticsPanels>
      
      {/* AI-Powered Insights */}
      <InsightsPanel>
        <h3>AI-Powered Insights & Recommendations</h3>
        <InsightsList>
          {kpis?.insights.map(insight => (
            <InsightCard key={insight.id} severity={insight.severity}>
              <InsightIcon type={insight.type} />
              <InsightContent>
                <h4>{insight.title}</h4>
                <p>{insight.description}</p>
                {insight.recommendation && (
                  <Recommendation>{insight.recommendation}</Recommendation>
                )}
              </InsightContent>
              <InsightAction>
                <Button onClick={() => takeAction(insight)}>
                  {insight.actionLabel}
                </Button>
              </InsightAction>
            </InsightCard>
          ))}
        </InsightsList>
      </InsightsPanel>
    </DashboardLayout>
  );
};
```

## 2. User Analytics System

### User Behavior Tracking

```python
# analytics_service/user_analytics.py
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import pandas as pd
from sqlalchemy import func
import asyncio

class UserAnalyticsService:
    """
    Comprehensive user analytics and behavior tracking
    """
    
    def __init__(self):
        self.db = TimescaleDBConnection()
        self.redis = RedisClient()
        self.ml_engine = PredictiveAnalytics()
        
    async def track_user_event(
        self,
        user_id: str,
        tenant_id: str,
        event_type: str,
        event_data: Dict
    ):
        """
        Track user events in real-time
        """
        event = {
            "timestamp": datetime.utcnow(),
            "user_id": user_id,
            "tenant_id": tenant_id,
            "event_type": event_type,
            "session_id": event_data.get("session_id"),
            "ip_address": event_data.get("ip_address"),
            "user_agent": event_data.get("user_agent"),
            "page_url": event_data.get("page_url"),
            "action": event_data.get("action"),
            "metadata": event_data.get("metadata", {})
        }
        
        # Store in TimescaleDB for historical analysis
        await self.db.insert_event("user_events", event)
        
        # Update real-time metrics in Redis
        await self.update_realtime_metrics(user_id, tenant_id, event_type)
        
        # Check for anomalies
        if await self.detect_anomaly(event):
            await self.trigger_anomaly_alert(event)
        
    async def get_user_analytics(
        self,
        tenant_id: Optional[str] = None,
        date_range: Dict = None
    ) -> Dict:
        """
        Get comprehensive user analytics
        """
        # Default to last 30 days
        if not date_range:
            date_range = {
                "start": datetime.utcnow() - timedelta(days=30),
                "end": datetime.utcnow()
            }
        
        analytics = {
            "summary": await self.get_user_summary(tenant_id, date_range),
            "behavior": await self.get_user_behavior(tenant_id, date_range),
            "cohorts": await self.analyze_cohorts(tenant_id, date_range),
            "funnel": await self.analyze_funnel(tenant_id, date_range),
            "retention": await self.calculate_retention(tenant_id, date_range),
            "segmentation": await self.segment_users(tenant_id)
        }
        
        return analytics
    
    async def get_user_summary(
        self,
        tenant_id: Optional[str],
        date_range: Dict
    ) -> Dict:
        """
        Get user summary metrics
        """
        query = """
        WITH user_metrics AS (
            SELECT 
                DATE(timestamp) as date,
                COUNT(DISTINCT user_id) as dau,
                COUNT(DISTINCT session_id) as sessions,
                COUNT(*) as total_events,
                AVG(EXTRACT(EPOCH FROM (
                    MAX(timestamp) - MIN(timestamp)
                ))) as avg_session_duration
            FROM user_events
            WHERE timestamp BETWEEN %(start)s AND %(end)s
                AND (%(tenant_id)s IS NULL OR tenant_id = %(tenant_id)s)
            GROUP BY DATE(timestamp)
        ),
        monthly_active AS (
            SELECT COUNT(DISTINCT user_id) as mau
            FROM user_events
            WHERE timestamp >= %(start)s - INTERVAL '30 days'
                AND timestamp <= %(end)s
                AND (%(tenant_id)s IS NULL OR tenant_id = %(tenant_id)s)
        )
        SELECT 
            AVG(dau) as avg_dau,
            MAX(dau) as peak_dau,
            (SELECT mau FROM monthly_active) as mau,
            AVG(sessions) as avg_sessions,
            AVG(avg_session_duration) as avg_session_duration,
            SUM(total_events) as total_events
        FROM user_metrics
        """
        
        result = await self.db.fetch_one(query, {
            "start": date_range["start"],
            "end": date_range["end"],
            "tenant_id": tenant_id
        })
        
        return {
            "avg_dau": result["avg_dau"],
            "peak_dau": result["peak_dau"],
            "mau": result["mau"],
            "dau_mau_ratio": (result["avg_dau"] / result["mau"] * 100) if result["mau"] > 0 else 0,
            "avg_sessions_per_day": result["avg_sessions"],
            "avg_session_duration": self.format_duration(result["avg_session_duration"]),
            "total_events": result["total_events"]
        }
    
    async def analyze_cohorts(
        self,
        tenant_id: Optional[str],
        date_range: Dict
    ) -> Dict:
        """
        Cohort analysis for user retention
        """
        query = """
        WITH cohorts AS (
            SELECT 
                user_id,
                DATE_TRUNC('week', MIN(timestamp)) as cohort_week,
                tenant_id
            FROM user_events
            WHERE event_type = 'signup'
                AND timestamp BETWEEN %(start)s AND %(end)s
                AND (%(tenant_id)s IS NULL OR tenant_id = %(tenant_id)s)
            GROUP BY user_id, tenant_id
        ),
        cohort_activity AS (
            SELECT 
                c.cohort_week,
                DATE_TRUNC('week', e.timestamp) as activity_week,
                COUNT(DISTINCT c.user_id) as users
            FROM cohorts c
            JOIN user_events e ON c.user_id = e.user_id
            WHERE e.timestamp >= c.cohort_week
            GROUP BY c.cohort_week, activity_week
        )
        SELECT 
            cohort_week,
            activity_week,
            users,
            EXTRACT(EPOCH FROM (activity_week - cohort_week)) / 604800 as weeks_since_signup
        FROM cohort_activity
        ORDER BY cohort_week, activity_week
        """
        
        results = await self.db.fetch_all(query, {
            "start": date_range["start"],
            "end": date_range["end"],
            "tenant_id": tenant_id
        })
        
        # Process into cohort retention matrix
        cohorts = {}
        for row in results:
            cohort = str(row["cohort_week"])
            week = int(row["weeks_since_signup"])
            
            if cohort not in cohorts:
                cohorts[cohort] = {}
            
            cohorts[cohort][f"week_{week}"] = row["users"]
        
        return cohorts
    
    async def analyze_funnel(
        self,
        tenant_id: Optional[str],
        date_range: Dict,
        steps: List[str] = None
    ) -> Dict:
        """
        Funnel analysis for conversion tracking
        """
        if not steps:
            steps = ["landing_page", "signup", "activation", "first_purchase", "retention"]
        
        funnel_data = []
        
        for i, step in enumerate(steps):
            query = """
            SELECT COUNT(DISTINCT user_id) as users
            FROM user_events
            WHERE event_type = %(step)s
                AND timestamp BETWEEN %(start)s AND %(end)s
                AND (%(tenant_id)s IS NULL OR tenant_id = %(tenant_id)s)
            """
            
            result = await self.db.fetch_one(query, {
                "step": step,
                "start": date_range["start"],
                "end": date_range["end"],
                "tenant_id": tenant_id
            })
            
            funnel_data.append({
                "step": step,
                "users": result["users"],
                "conversion_rate": 0  # Will calculate after
            })
        
        # Calculate conversion rates
        for i in range(len(funnel_data)):
            if i == 0:
                funnel_data[i]["conversion_rate"] = 100
            else:
                if funnel_data[i-1]["users"] > 0:
                    rate = (funnel_data[i]["users"] / funnel_data[i-1]["users"]) * 100
                    funnel_data[i]["conversion_rate"] = round(rate, 2)
        
        return {
            "funnel": funnel_data,
            "overall_conversion": funnel_data[-1]["conversion_rate"] if funnel_data else 0
        }
```

## 3. Service Performance Reporting

### Service Health & SLA Monitoring

```python
# analytics_service/service_analytics.py
from typing import Dict, List
import aiohttp
from prometheus_client import CollectorRegistry, generate_latest

class ServiceAnalytics:
    """
    Monitor service performance and SLA compliance
    """
    
    def __init__(self):
        self.db = TimescaleDBConnection()
        self.prometheus = PrometheusClient()
        self.alert_manager = AlertManager()
        
    async def collect_service_metrics(self):
        """
        Collect metrics from all services
        """
        services = await self.get_all_services()
        
        for service in services:
            try:
                # Collect basic health metrics
                health = await self.check_service_health(service)
                
                # Collect performance metrics
                performance = await self.get_performance_metrics(service)
                
                # Store in TimescaleDB
                await self.store_metrics(service, health, performance)
                
                # Check SLA compliance
                await self.check_sla_compliance(service, performance)
                
            except Exception as e:
                await self.handle_collection_error(service, e)
    
    async def get_performance_metrics(self, service: Dict) -> Dict:
        """
        Get detailed performance metrics
        """
        # Query Prometheus for service metrics
        queries = {
            "response_time": f'http_request_duration_seconds{{service="{service["name"]}"}}',
            "request_rate": f'rate(http_requests_total{{service="{service["name"]}"}}[5m])',
            "error_rate": f'rate(http_requests_total{{service="{service["name"]}",status=~"5.."}}[5m])',
            "cpu_usage": f'container_cpu_usage_seconds_total{{name="{service["container_name"]}"}}',
            "memory_usage": f'container_memory_usage_bytes{{name="{service["container_name"]}"}}',
            "network_io": f'container_network_receive_bytes_total{{name="{service["container_name"]}"}}'
        }
        
        metrics = {}
        for metric_name, query in queries.items():
            result = await self.prometheus.query(query)
            metrics[metric_name] = self.parse_prometheus_result(result)
        
        return metrics
    
    async def check_sla_compliance(self, service: Dict, metrics: Dict) -> Dict:
        """
        Check if service meets SLA requirements
        """
        sla_config = await self.get_sla_config(service["id"])
        
        violations = []
        compliance_score = 100
        
        # Check uptime SLA
        if metrics.get("uptime_percentage", 100) < sla_config["min_uptime"]:
            violations.append({
                "type": "uptime",
                "expected": sla_config["min_uptime"],
                "actual": metrics["uptime_percentage"],
                "severity": "critical"
            })
            compliance_score -= 20
        
        # Check response time SLA
        if metrics.get("response_time", {}).get("p95", 0) > sla_config["max_response_time_p95"]:
            violations.append({
                "type": "response_time",
                "expected": sla_config["max_response_time_p95"],
                "actual": metrics["response_time"]["p95"],
                "severity": "warning"
            })
            compliance_score -= 10
        
        # Check error rate SLA
        if metrics.get("error_rate", 0) > sla_config["max_error_rate"]:
            violations.append({
                "type": "error_rate",
                "expected": sla_config["max_error_rate"],
                "actual": metrics["error_rate"],
                "severity": "warning"
            })
            compliance_score -= 15
        
        # Store SLA compliance data
        await self.store_sla_compliance(service["id"], compliance_score, violations)
        
        # Send alerts for violations
        if violations:
            await self.alert_manager.send_sla_violation_alert(service, violations)
        
        return {
            "compliant": len(violations) == 0,
            "score": compliance_score,
            "violations": violations
        }
    
    async def generate_service_report(
        self,
        service_id: str,
        date_range: Dict,
        include_predictions: bool = True
    ) -> Dict:
        """
        Generate comprehensive service report
        """
        report = {
            "service_id": service_id,
            "period": date_range,
            "generated_at": datetime.utcnow(),
            "summary": {},
            "performance": {},
            "incidents": [],
            "sla_compliance": {},
            "predictions": {}
        }
        
        # Get summary statistics
        summary_query = """
        SELECT 
            AVG(uptime_percentage) as avg_uptime,
            MIN(uptime_percentage) as min_uptime,
            AVG(response_time_p50) as avg_response_time,
            MAX(response_time_p95) as max_response_time_p95,
            AVG(error_rate) as avg_error_rate,
            COUNT(DISTINCT DATE(timestamp)) as days_monitored,
            SUM(CASE WHEN incident_id IS NOT NULL THEN 1 ELSE 0 END) as total_incidents
        FROM service_metrics
        WHERE service_id = %(service_id)s
            AND timestamp BETWEEN %(start)s AND %(end)s
        """
        
        summary = await self.db.fetch_one(summary_query, {
            "service_id": service_id,
            "start": date_range["start"],
            "end": date_range["end"]
        })
        
        report["summary"] = {
            "uptime": {
                "average": f"{summary['avg_uptime']:.2f}%",
                "minimum": f"{summary['min_uptime']:.2f}%"
            },
            "response_time": {
                "average": f"{summary['avg_response_time']:.2f}ms",
                "p95_max": f"{summary['max_response_time_p95']:.2f}ms"
            },
            "error_rate": f"{summary['avg_error_rate']:.4f}%",
            "incidents": summary["total_incidents"],
            "monitoring_days": summary["days_monitored"]
        }
        
        # Get performance trends
        report["performance"] = await self.get_performance_trends(service_id, date_range)
        
        # Get incidents
        report["incidents"] = await self.get_incidents(service_id, date_range)
        
        # Get SLA compliance
        report["sla_compliance"] = await self.get_sla_compliance_report(service_id, date_range)
        
        # Generate predictions if requested
        if include_predictions:
            report["predictions"] = await self.generate_predictions(service_id)
        
        return report
```

## 4. Real-time Monitoring Dashboard

### Live Metrics Streaming

```typescript
// admin-portal/src/components/analytics/RealTimeMonitoring.tsx
import { useEffect, useState, useRef } from 'react';
import { Line } from 'react-chartjs-2';
import { useWebSocket } from '@/hooks/useWebSocket';

export const RealTimeMonitoring: React.FC = () => {
  const [metrics, setMetrics] = useState<RealTimeMetrics>({
    timestamp: [],
    cpu: [],
    memory: [],
    requests: [],
    errors: [],
    activeUsers: []
  });
  
  const ws = useWebSocket('/ws/metrics/realtime');
  const chartRef = useRef(null);
  
  useEffect(() => {
    // Subscribe to real-time metrics
    ws.on('metrics', (data) => {
      setMetrics(prev => {
        // Keep only last 100 data points
        const updated = { ...prev };
        
        Object.keys(data).forEach(key => {
          if (updated[key]) {
            updated[key] = [...updated[key].slice(-99), data[key]];
          }
        });
        
        updated.timestamp = [...updated.timestamp.slice(-99), new Date()];
        
        return updated;
      });
    });
    
    return () => ws.close();
  }, []);
  
  return (
    <MonitoringDashboard>
      <Header>
        <h2>Real-Time System Monitoring</h2>
        <StatusIndicator status={getSystemStatus(metrics)} />
        <RefreshRate>Updates every 1 second</RefreshRate>
      </Header>
      
      {/* Live Metrics Grid */}
      <MetricsGrid>
        <MetricCard>
          <MetricHeader>
            <Icon name="cpu" />
            <span>CPU Usage</span>
            <Badge>{metrics.cpu[metrics.cpu.length - 1]?.toFixed(1)}%</Badge>
          </MetricHeader>
          <SparklineChart
            data={metrics.cpu}
            color={getCPUColor(metrics.cpu[metrics.cpu.length - 1])}
            height={60}
          />
        </MetricCard>
        
        <MetricCard>
          <MetricHeader>
            <Icon name="memory" />
            <span>Memory</span>
            <Badge>{formatBytes(metrics.memory[metrics.memory.length - 1])}</Badge>
          </MetricHeader>
          <SparklineChart
            data={metrics.memory}
            color="#3b82f6"
            height={60}
          />
        </MetricCard>
        
        <MetricCard>
          <MetricHeader>
            <Icon name="activity" />
            <span>Requests/sec</span>
            <Badge>{metrics.requests[metrics.requests.length - 1]}</Badge>
          </MetricHeader>
          <SparklineChart
            data={metrics.requests}
            color="#10b981"
            height={60}
          />
        </MetricCard>
        
        <MetricCard>
          <MetricHeader>
            <Icon name="alert" />
            <span>Error Rate</span>
            <Badge status={getErrorStatus(metrics.errors[metrics.errors.length - 1])}>
              {metrics.errors[metrics.errors.length - 1]?.toFixed(2)}%
            </Badge>
          </MetricHeader>
          <SparklineChart
            data={metrics.errors}
            color={getErrorColor(metrics.errors[metrics.errors.length - 1])}
            height={60}
          />
        </MetricCard>
      </MetricsGrid>
      
      {/* Live Activity Feed */}
      <Grid cols={2} gap={4}>
        <Panel title="Live Activity Feed">
          <ActivityFeed>
            <ActivityStream />
          </ActivityFeed>
        </Panel>
        
        <Panel title="Active Alerts">
          <AlertsList>
            <ActiveAlerts />
          </AlertsList>
        </Panel>
      </Grid>
      
      {/* Service Status Grid */}
      <Panel title="Service Status">
        <ServiceStatusGrid />
      </Panel>
    </MonitoringDashboard>
  );
};

// Activity Stream Component
const ActivityStream: React.FC = () => {
  const [activities, setActivities] = useState<Activity[]>([]);
  const ws = useWebSocket('/ws/activity/stream');
  
  useEffect(() => {
    ws.on('activity', (activity) => {
      setActivities(prev => [activity, ...prev.slice(0, 49)]); // Keep last 50
    });
  }, []);
  
  return (
    <ActivityList>
      {activities.map((activity, index) => (
        <ActivityItem key={activity.id} fadeIn={index === 0}>
          <ActivityTime>{formatTime(activity.timestamp)}</ActivityTime>
          <ActivityIcon type={activity.type} />
          <ActivityContent>
            <ActivityUser>{activity.user}</ActivityUser>
            <ActivityAction>{activity.action}</ActivityAction>
            {activity.details && (
              <ActivityDetails>{activity.details}</ActivityDetails>
            )}
          </ActivityContent>
        </ActivityItem>
      ))}
    </ActivityList>
  );
};
```

## 5. Custom Report Builder

### Visual Report Designer

```typescript
// admin-portal/src/components/analytics/ReportBuilder.tsx
import { useState } from 'react';
import { DragDropContext, Droppable, Draggable } from 'react-beautiful-dnd';

export const ReportBuilder: React.FC = () => {
  const [report, setReport] = useState<ReportConfig>({
    name: '',
    schedule: 'manual',
    recipients: [],
    sections: []
  });
  
  const [availableWidgets] = useState<Widget[]>([
    { id: 'user-growth', type: 'chart', name: 'User Growth' },
    { id: 'revenue', type: 'chart', name: 'Revenue Analytics' },
    { id: 'service-health', type: 'table', name: 'Service Health' },
    { id: 'sla-compliance', type: 'metric', name: 'SLA Compliance' },
    { id: 'custom-query', type: 'custom', name: 'Custom SQL Query' }
  ]);
  
  return (
    <ReportBuilderContainer>
      <Header>
        <h2>Custom Report Builder</h2>
        <SaveButton onClick={saveReport}>Save Report</SaveButton>
      </Header>
      
      <BuilderLayout>
        {/* Left Panel: Available Widgets */}
        <WidgetPanel>
          <h3>Available Widgets</h3>
          <WidgetList>
            {availableWidgets.map(widget => (
              <WidgetCard key={widget.id} draggable>
                <WidgetIcon type={widget.type} />
                <WidgetName>{widget.name}</WidgetName>
                <AddButton onClick={() => addWidget(widget)}>+</AddButton>
              </WidgetCard>
            ))}
          </WidgetList>
        </WidgetPanel>
        
        {/* Center: Report Canvas */}
        <ReportCanvas>
          <ReportSettings>
            <TextField
              label="Report Name"
              value={report.name}
              onChange={(e) => updateReport('name', e.target.value)}
            />
            
            <SelectField
              label="Schedule"
              value={report.schedule}
              options={[
                { value: 'manual', label: 'Manual' },
                { value: 'daily', label: 'Daily' },
                { value: 'weekly', label: 'Weekly' },
                { value: 'monthly', label: 'Monthly' }
              ]}
            />
            
            <MultiSelect
              label="Recipients"
              value={report.recipients}
              options={availableRecipients}
              onChange={(recipients) => updateReport('recipients', recipients)}
            />
          </ReportSettings>
          
          <DragDropContext onDragEnd={handleDragEnd}>
            <Droppable droppableId="report-sections">
              {(provided) => (
                <ReportSections {...provided.droppableProps} ref={provided.innerRef}>
                  {report.sections.map((section, index) => (
                    <Draggable key={section.id} draggableId={section.id} index={index}>
                      {(provided) => (
                        <ReportSection
                          ref={provided.innerRef}
                          {...provided.draggableProps}
                          {...provided.dragHandleProps}
                        >
                          <SectionHeader>
                            <DragHandle />
                            <SectionTitle>{section.title}</SectionTitle>
                            <SectionActions>
                              <IconButton icon="settings" onClick={() => configureSection(section)} />
                              <IconButton icon="delete" onClick={() => removeSection(section)} />
                            </SectionActions>
                          </SectionHeader>
                          
                          <SectionContent>
                            {renderWidget(section.widget)}
                          </SectionContent>
                        </ReportSection>
                      )}
                    </Draggable>
                  ))}
                  {provided.placeholder}
                </ReportSections>
              )}
            </Droppable>
          </DragDropContext>
        </ReportCanvas>
        
        {/* Right: Preview */}
        <PreviewPanel>
          <h3>Report Preview</h3>
          <ReportPreview report={report} />
        </PreviewPanel>
      </BuilderLayout>
    </ReportBuilderContainer>
  );
};
```

## 6. Analytics Data Pipeline

### Data Collection & Processing

```python
# analytics_service/data_pipeline.py
import asyncio
from typing import Dict, List
from aiokafka import AIOKafkaConsumer, AIOKafkaProducer
import json

class AnalyticsDataPipeline:
    """
    Real-time data pipeline for analytics
    """
    
    def __init__(self):
        self.consumer = None
        self.producer = None
        self.processors = {}
        self.storage = AnalyticsStorage()
        
    async def start(self):
        """
        Start the data pipeline
        """
        # Initialize Kafka consumer
        self.consumer = AIOKafkaConsumer(
            'analytics-events',
            bootstrap_servers='localhost:9092',
            value_deserializer=lambda m: json.loads(m.decode('utf-8'))
        )
        
        # Initialize Kafka producer
        self.producer = AIOKafkaProducer(
            bootstrap_servers='localhost:9092',
            value_serializer=lambda v: json.dumps(v).encode('utf-8')
        )
        
        await self.consumer.start()
        await self.producer.start()
        
        # Start processing
        asyncio.create_task(self.process_events())
        
    async def process_events(self):
        """
        Process incoming analytics events
        """
        async for msg in self.consumer:
            try:
                event = msg.value
                event_type = event.get('type')
                
                # Route to appropriate processor
                processor = self.processors.get(event_type)
                if processor:
                    processed_data = await processor(event)
                    
                    # Store processed data
                    await self.storage.store(processed_data)
                    
                    # Send to real-time dashboard
                    await self.send_to_dashboard(processed_data)
                    
                    # Check for alerts
                    await self.check_alerts(processed_data)
                    
            except Exception as e:
                await self.handle_processing_error(msg, e)
    
    async def send_to_dashboard(self, data: Dict):
        """
        Send processed data to real-time dashboard
        """
        await self.producer.send(
            'dashboard-updates',
            value={
                'timestamp': datetime.utcnow().isoformat(),
                'data': data
            }
        )
```

## 7. Predictive Analytics

### ML-Powered Predictions

```python
# analytics_service/predictive_analytics.py
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
import numpy as np

class PredictiveAnalytics:
    """
    Machine learning for predictive insights
    """
    
    def __init__(self):
        self.models = {}
        self.scalers = {}
        self.load_models()
        
    async def predict_user_churn(
        self,
        tenant_id: str,
        user_features: Dict
    ) -> Dict:
        """
        Predict probability of user churn
        """
        # Feature engineering
        features = self.prepare_churn_features(user_features)
        
        # Get model for tenant
        model = self.models.get(f'churn_{tenant_id}')
        if not model:
            model = self.models['churn_default']
        
        # Make prediction
        churn_probability = model.predict_proba(features)[0][1]
        
        # Get feature importance
        important_factors = self.get_churn_factors(model, features)
        
        return {
            'churn_probability': float(churn_probability),
            'risk_level': self.get_risk_level(churn_probability),
            'factors': important_factors,
            'recommendations': self.get_retention_recommendations(
                churn_probability,
                important_factors
            )
        }
    
    async def forecast_revenue(
        self,
        tenant_id: str,
        horizon_days: int = 30
    ) -> Dict:
        """
        Forecast revenue for next N days
        """
        # Get historical data
        historical = await self.get_revenue_history(tenant_id)
        
        # Prepare time series features
        X, y = self.prepare_time_series_features(historical)
        
        # Train or load model
        model = self.get_revenue_model(tenant_id)
        
        # Make predictions
        predictions = []
        last_features = X[-1]
        
        for day in range(horizon_days):
            pred = model.predict(last_features.reshape(1, -1))[0]
            predictions.append({
                'date': datetime.utcnow() + timedelta(days=day+1),
                'predicted_revenue': float(pred),
                'confidence_interval': self.calculate_confidence_interval(model, last_features)
            })
            
            # Update features for next prediction
            last_features = self.update_features(last_features, pred)
        
        return {
            'forecast': predictions,
            'expected_total': sum(p['predicted_revenue'] for p in predictions),
            'growth_rate': self.calculate_growth_rate(historical, predictions),
            'seasonality': self.detect_seasonality(historical)
        }
    
    async def detect_anomalies(
        self,
        metric_type: str,
        values: List[float]
    ) -> List[Dict]:
        """
        Detect anomalies in metrics
        """
        from scipy import stats
        
        # Calculate z-scores
        z_scores = np.abs(stats.zscore(values))
        
        # Find anomalies (z-score > 3)
        anomalies = []
        for i, (value, z_score) in enumerate(zip(values, z_scores)):
            if z_score > 3:
                anomalies.append({
                    'index': i,
                    'value': value,
                    'z_score': float(z_score),
                    'severity': 'high' if z_score > 4 else 'medium'
                })
        
        return anomalies
```

## 8. Export & Scheduling System

### Automated Report Generation

```python
# analytics_service/report_generator.py
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, Paragraph
import xlsxwriter
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase

class ReportGenerator:
    """
    Generate and distribute analytics reports
    """
    
    def __init__(self):
        self.scheduler = AsyncScheduler()
        self.email_service = EmailService()
        
    async def generate_scheduled_reports(self):
        """
        Generate all scheduled reports
        """
        scheduled_reports = await self.get_scheduled_reports()
        
        for report_config in scheduled_reports:
            if self.should_generate(report_config):
                try:
                    # Generate report
                    report_data = await self.collect_report_data(report_config)
                    
                    # Format based on type
                    if report_config['format'] == 'pdf':
                        report_file = await self.generate_pdf_report(report_data)
                    elif report_config['format'] == 'excel':
                        report_file = await self.generate_excel_report(report_data)
                    else:
                        report_file = await self.generate_html_report(report_data)
                    
                    # Send to recipients
                    await self.distribute_report(
                        report_file,
                        report_config['recipients'],
                        report_config['name']
                    )
                    
                    # Log generation
                    await self.log_report_generation(report_config)
                    
                except Exception as e:
                    await self.handle_generation_error(report_config, e)
    
    async def generate_pdf_report(self, data: Dict) -> bytes:
        """
        Generate PDF report
        """
        from io import BytesIO
        buffer = BytesIO()
        
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        story = []
        
        # Add title
        story.append(Paragraph(data['title'], self.title_style))
        
        # Add summary section
        story.append(Paragraph('Executive Summary', self.heading_style))
        story.append(Paragraph(data['summary'], self.body_style))
        
        # Add metrics table
        if 'metrics' in data:
            table_data = [['Metric', 'Value', 'Change']]
            for metric in data['metrics']:
                table_data.append([
                    metric['name'],
                    metric['value'],
                    metric['change']
                ])
            
            table = Table(table_data)
            table.setStyle(self.table_style)
            story.append(table)
        
        # Add charts
        for chart in data.get('charts', []):
            img = self.render_chart_image(chart)
            story.append(img)
        
        doc.build(story)
        buffer.seek(0)
        
        return buffer.read()
```

## Complete Docker Compose Integration

```yaml
# docker-compose.yml - Analytics Services Addition
version: '3.8'

services:
  # ... existing services ...
  
  # TimescaleDB for time-series data
  timescaledb:
    image: timescale/timescaledb:latest-pg15
    container_name: timescaledb
    environment:
      - POSTGRES_DB=analytics
      - POSTGRES_USER=analytics
      - POSTGRES_PASSWORD=analytics_password
    volumes:
      - timescale-data:/var/lib/postgresql/data
      - ./scripts/init-timescale.sql:/docker-entrypoint-initdb.d/init.sql
    ports:
      - "5433:5432"
    networks:
      - digital-store-network

  # Analytics Service
  analytics-service:
    build: ./services/analytics
    container_name: analytics-service
    environment:
      - TIMESCALE_URL=postgresql://analytics:analytics_password@timescaledb:5432/analytics
      - REDIS_URL=redis://redis:6379
      - KAFKA_BOOTSTRAP_SERVERS=kafka:9092
    depends_on:
      - timescaledb
      - redis
      - kafka
    networks:
      - digital-store-network

  # Grafana for visualization
  grafana:
    image: grafana/grafana:latest
    container_name: grafana
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
      - GF_INSTALL_PLUGINS=grafana-piechart-panel
    volumes:
      - grafana-data:/var/lib/grafana
      - ./grafana/provisioning:/etc/grafana/provisioning
    ports:
      - "3030:3000"
    networks:
      - digital-store-network

  # Apache Kafka for event streaming
  kafka:
    image: confluentinc/cp-kafka:latest
    container_name: kafka
    environment:
      - KAFKA_BROKER_ID=1
      - KAFKA_ZOOKEEPER_CONNECT=zookeeper:2181
      - KAFKA_ADVERTISED_LISTENERS=PLAINTEXT://kafka:9092
      - KAFKA_AUTO_CREATE_TOPICS_ENABLE=true
    depends_on:
      - zookeeper
    networks:
      - digital-store-network

  # Zookeeper for Kafka
  zookeeper:
    image: confluentinc/cp-zookeeper:latest
    container_name: zookeeper
    environment:
      - ZOOKEEPER_CLIENT_PORT=2181
      - ZOOKEEPER_TICK_TIME=2000
    networks:
      - digital-store-network

volumes:
  timescale-data:
  grafana-data:
```

## Summary

This comprehensive reporting and analytics system provides:

### ✅ **Executive Dashboard**
- Real-time KPIs and business metrics
- Revenue analytics with forecasting
- User growth and engagement tracking
- AI-powered insights and recommendations

### ✅ **User Analytics**
- Detailed behavior tracking
- Cohort analysis for retention
- Funnel analysis for conversion
- User segmentation

### ✅ **Service Performance**
- Real-time health monitoring
- SLA compliance tracking
- Performance trending
- Incident tracking and analysis

### ✅ **Custom Reporting**
- Visual report builder
- Scheduled report generation
- Multiple export formats (PDF, Excel, CSV)
- Automated distribution

### ✅ **Predictive Analytics**
- User churn prediction
- Revenue forecasting
- Anomaly detection
- Capacity planning

### ✅ **Real-time Monitoring**
- Live metrics streaming
- Activity feed
- Alert management
- Service status grid

The system enables admins to make data-driven decisions with comprehensive insights into user behavior, service performance, revenue trends, and system health - all without Kubernetes complexity!
