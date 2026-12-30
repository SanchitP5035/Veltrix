
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip } from 'recharts'
import type { PageProps } from './types'
import {
  Page,
  Hero,
  KPIs,
  money,
  number,
  pct,
  rows,
  hasProfit,
  panel,
  palette,
  tooltip,
  Trend,
  Ranking,
  InsightCards
} from './shared'

interface DashboardProps extends PageProps {
  onNavigate: (page: string) => void
}

export default function ExecutiveDashboard({
  dataset: d,
  onNavigate
}: DashboardProps) {

  const k = d.kpis
  const c = d.currency

  const categories = rows(d, 'categories')

  const pie =
    categories.every(r => r.revenue >= 0) &&
    categories.some(r => r.revenue > 0)

  const hasMarkets = rows(d, 'markets').length > 0

  return (
    <Page>

      <Hero
        title="Your business at a glance."
        subtitle="Financial performance, commercial activity and strategic insights."
        dataset={d}
      />

      <KPIs items={[
        {
          name: 'Total Revenue',
          value: money(k['Total Revenue'], c),
          destination: 'Sales Analytics',
          onClick: () => onNavigate('Sales Analytics')
        },
        {
          name: 'Total Profit',
          value: money(k['Total Profit'], c),
          color: '#34d399',
          destination: 'Sales Analytics',
          onClick: () => onNavigate('Sales Analytics')
        },
        {
          name: 'Total Orders',
          value: number(k['Total Orders']),
          destination: 'Sales Analytics',
          onClick: () => onNavigate('Sales Analytics')
        },
        {
          name: 'Profit Margin',
          value: pct(k['Profit Margin (%)']),
          destination: 'Sales Analytics',
          onClick: () => onNavigate('Sales Analytics')
        },
        {
          name: 'Total Customers',
          value: number(k['Total Customers']),
          destination: 'Customer Intelligence',
          onClick: () => onNavigate('Customer Intelligence')
        },
        {
          name: 'Global Coverage',
          value: number(k['Total Countries']),
          destination: 'Geographical Intelligence',
          onClick: () => onNavigate('Geographical Intelligence')
        },
        {
          name: 'Units Sold',
          value: number(k['Total Units Sold']),
          destination: 'Product Intelligence',
          onClick: () => onNavigate('Product Intelligence')
        },
        {
          name: 'Average Order Value',
          value: money(k['Average Order Value'], c),
          destination: 'Sales Analytics',
          onClick: () => onNavigate('Sales Analytics')
        }
      ]}/>

      <div className="grid gap-6 xl:grid-cols-3">

        <div className="min-w-0 xl:col-span-2">
          <Trend
            data={rows(d, 'monthly')}
            currency={c}
            profit={hasProfit(d)}
          />
        </div>

        {pie ? (
          <section className={panel}>

            <h3 className="font-semibold text-lg">
              Revenue distribution
            </h3>

            <div className="h-[250px]">

              <ResponsiveContainer width="100%" height="100%">

                <PieChart>

                  <Pie
                    data={categories}
                    dataKey="revenue"
                    nameKey="category"
                    innerRadius={65}
                    outerRadius={90}
                    paddingAngle={3}
                  >
                    {categories.map((_, i) => (
                      <Cell
                        key={i}
                        fill={palette[i % palette.length]}
                      />
                    ))}
                  </Pie>

                  <Tooltip
                    contentStyle={tooltip}
                    formatter={v => money(v, c)}
                  />

                </PieChart>

              </ResponsiveContainer>

            </div>

            <div className="space-y-2">

              {categories.slice(0, 8).map((r, i) => (
                <div
                  key={i}
                  className="flex justify-between gap-3 text-xs"
                >
                  <span
                    style={{ color: palette[i % palette.length] }}
                  >
                    {String(r.category ?? 'Unknown')}
                  </span>

                  <span>{money(r.revenue, c)}</span>

                </div>
              ))}

            </div>

          </section>
        ) : (
          <Ranking
            title="Category revenue"
            data={categories}
            nameKey="category"
            currency={c}
          />
        )}

      </div>

      <Ranking
        title={
          hasMarkets
            ? 'Global market performance'
            : 'Country performance'
        }
        data={rows(d, hasMarkets ? 'markets' : 'countries')}
        nameKey={hasMarkets ? 'market' : 'country'}
        currency={c}
      />

      <section className={panel}>

        <h3 className="mb-4 text-lg font-semibold">
          Strategic intelligence
        </h3>

        {d.insights.length ? (
          <InsightCards data={d.insights.slice(0, 6)} />
        ) : (
          <p className="text-slate-400">
            No insights available.
          </p>
        )}

      </section>

    </Page>
  )
}
