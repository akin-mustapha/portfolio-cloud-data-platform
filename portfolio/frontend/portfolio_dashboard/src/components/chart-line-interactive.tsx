"use client"

import * as React from "react"
import { CartesianGrid, Line, LineChart, XAxis } from "recharts"

import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"
import {
  ChartContainer,
  ChartTooltip,
  ChartTooltipContent,
  type ChartConfig,
} from "@/components/ui/chart"

// import { getPortfolioSummary } from "@/api/client"

export const description = "An interactive line chart"

// getPortfolioSummary().then((data) => {
//   console.log("Portfolio Summary:", data);
// }).catch((error) => {
//   console.error("Error:", error);
// });

const chartData = [
  { date: "2024-04-01", total_value: 222, total_value_investmented: 150 },
  { date: "2024-04-02", total_value: 97, total_value_investmented: 180 },
  { date: "2024-04-03", total_value: 167, total_value_investmented: 120 },
  { date: "2024-04-04", total_value: 242, total_value_investmented: 260 },
  { date: "2024-04-05", total_value: 373, total_value_investmented: 290 },
  { date: "2024-04-06", total_value: 301, total_value_investmented: 340 },
  { date: "2024-04-07", total_value: 245, total_value_investmented: 180 },
  { date: "2024-04-08", total_value: 409, total_value_investmented: 320 },
  { date: "2024-04-09", total_value: 59, total_value_investmented: 110 },
  { date: "2024-04-10", total_value: 261, total_value_investmented: 190 },
  { date: "2024-04-11", total_value: 327, total_value_investmented: 350 },
  { date: "2024-04-12", total_value: 292, total_value_investmented: 210 },
  { date: "2024-04-13", total_value: 342, total_value_investmented: 380 },
  { date: "2024-04-14", total_value: 137, total_value_investmented: 220 },
  { date: "2024-04-15", total_value: 120, total_value_investmented: 170 },
  { date: "2024-04-16", total_value: 138, total_value_investmented: 190 },
  { date: "2024-04-17", total_value: 446, total_value_investmented: 360 },
  { date: "2024-04-18", total_value: 364, total_value_investmented: 410 },
  { date: "2024-04-19", total_value: 243, total_value_investmented: 180 },
  { date: "2024-04-20", total_value: 89, total_value_investmented: 150 },
  { date: "2024-04-21", total_value: 137, total_value_investmented: 200 },
  { date: "2024-04-22", total_value: 224, total_value_investmented: 170 },
  { date: "2024-04-23", total_value: 138, total_value_investmented: 230 },
  { date: "2024-04-24", total_value: 387, total_value_investmented: 290 },
  { date: "2024-04-25", total_value: 215, total_value_investmented: 250 },
  { date: "2024-04-26", total_value: 75, total_value_investmented: 130 },
  { date: "2024-04-27", total_value: 383, total_value_investmented: 420 },
  { date: "2024-04-28", total_value: 122, total_value_investmented: 180 },
  { date: "2024-04-29", total_value: 315, total_value_investmented: 240 },
  { date: "2024-04-30", total_value: 454, total_value_investmented: 380 },
  { date: "2024-05-01", total_value: 165, total_value_investmented: 220 },
  { date: "2024-05-02", total_value: 293, total_value_investmented: 310 },
  { date: "2024-05-03", total_value: 247, total_value_investmented: 190 },
  { date: "2024-05-04", total_value: 385, total_value_investmented: 420 },
  { date: "2024-05-05", total_value: 481, total_value_investmented: 390 },
  { date: "2024-05-06", total_value: 498, total_value_investmented: 520 },
  { date: "2024-05-07", total_value: 388, total_value_investmented: 300 },
  { date: "2024-05-08", total_value: 149, total_value_investmented: 210 },
  { date: "2024-05-09", total_value: 227, total_value_investmented: 180 },
  { date: "2024-05-10", total_value: 293, total_value_investmented: 330 },
  { date: "2024-05-11", total_value: 335, total_value_investmented: 270 },
  { date: "2024-05-12", total_value: 197, total_value_investmented: 240 },
  { date: "2024-05-13", total_value: 197, total_value_investmented: 160 },
  { date: "2024-05-14", total_value: 448, total_value_investmented: 490 },
  { date: "2024-05-15", total_value: 473, total_value_investmented: 380 },
  { date: "2024-05-16", total_value: 338, total_value_investmented: 400 },
  { date: "2024-05-17", total_value: 499, total_value_investmented: 420 },
  { date: "2024-05-18", total_value: 315, total_value_investmented: 350 },
  { date: "2024-05-19", total_value: 235, total_value_investmented: 180 },
  { date: "2024-05-20", total_value: 177, total_value_investmented: 230 },
  { date: "2024-05-21", total_value: 82, total_value_investmented: 140 },
  { date: "2024-05-22", total_value: 81, total_value_investmented: 120 },
  { date: "2024-05-23", total_value: 252, total_value_investmented: 290 },
  { date: "2024-05-24", total_value: 294, total_value_investmented: 220 },
  { date: "2024-05-25", total_value: 201, total_value_investmented: 250 },
  { date: "2024-05-26", total_value: 213, total_value_investmented: 170 },
  { date: "2024-05-27", total_value: 420, total_value_investmented: 460 },
  { date: "2024-05-28", total_value: 233, total_value_investmented: 190 },
  { date: "2024-05-29", total_value: 78, total_value_investmented: 130 },
  { date: "2024-05-30", total_value: 340, total_value_investmented: 280 },
  { date: "2024-05-31", total_value: 178, total_value_investmented: 230 },
  { date: "2024-06-01", total_value: 178, total_value_investmented: 200 },
  { date: "2024-06-02", total_value: 470, total_value_investmented: 410 },
  { date: "2024-06-03", total_value: 103, total_value_investmented: 160 },
  { date: "2024-06-04", total_value: 439, total_value_investmented: 380 },
  { date: "2024-06-05", total_value: 88, total_value_investmented: 140 },
  { date: "2024-06-06", total_value: 294, total_value_investmented: 250 },
  { date: "2024-06-07", total_value: 323, total_value_investmented: 370 },
  { date: "2024-06-08", total_value: 385, total_value_investmented: 320 },
  { date: "2024-06-09", total_value: 438, total_value_investmented: 480 },
  { date: "2024-06-10", total_value: 155, total_value_investmented: 200 },
  { date: "2024-06-11", total_value: 92, total_value_investmented: 150 },
  { date: "2024-06-12", total_value: 492, total_value_investmented: 420 },
  { date: "2024-06-13", total_value: 81, total_value_investmented: 130 },
  { date: "2024-06-14", total_value: 426, total_value_investmented: 380 },
  { date: "2024-06-15", total_value: 307, total_value_investmented: 350 },
  { date: "2024-06-16", total_value: 371, total_value_investmented: 310 },
  { date: "2024-06-17", total_value: 475, total_value_investmented: 520 },
  { date: "2024-06-18", total_value: 107, total_value_investmented: 170 },
  { date: "2024-06-19", total_value: 341, total_value_investmented: 290 },
  { date: "2024-06-20", total_value: 408, total_value_investmented: 450 },
  { date: "2024-06-21", total_value: 169, total_value_investmented: 210 },
  { date: "2024-06-22", total_value: 317, total_value_investmented: 270 },
  { date: "2024-06-23", total_value: 480, total_value_investmented: 530 },
  { date: "2024-06-24", total_value: 132, total_value_investmented: 180 },
  { date: "2024-06-25", total_value: 141, total_value_investmented: 190 },
  { date: "2024-06-26", total_value: 434, total_value_investmented: 380 },
  { date: "2024-06-27", total_value: 448, total_value_investmented: 490 },
  { date: "2024-06-28", total_value: 149, total_value_investmented: 200 },
  { date: "2024-06-29", total_value: 103, total_value_investmented: 160 },
  { date: "2024-06-30", total_value: 446, total_value_investmented: 400 },
]

const chartConfig = {
  views: {
    label: "Page Views",
  },
  total_value: {
    label: "total_value",
    color: "var(--chart-1)",
  },
  mobile: {
    label: "total_value_investmented",
    color: "var(--chart-2)",
  },
} satisfies ChartConfig

export function ChartLineInteractive() {
  const [activeChart, setActiveChart] =
    React.useState<keyof typeof chartConfig>("total_value")

  const total = React.useMemo(
    () => ({
      total_value: chartData.reduce((acc, curr) => acc + curr.total_value, 0),
      total_value_investmented: chartData.reduce((acc, curr) => acc + curr.total_value_investmented, 0),
    }),
    []
  )

  return (
    <Card className="py-4 sm:py-0">
      <CardHeader className="flex flex-col items-stretch border-b p-0! sm:flex-row">
        <div className="flex flex-1 flex-col justify-center gap-1 px-6 pb-3 sm:pb-0">
          <CardTitle>Line Chart - Interactive</CardTitle>
          <CardDescription>
            Showing total visitors for the last 3 months
          </CardDescription>
        </div>
        <div className="flex">
          {["desktop", "total_value_investmented"].map((key) => {
            const chart = key as keyof typeof chartConfig
            return (
              <button
                key={chart}
                data-active={activeChart === chart}
                className="flex flex-1 flex-col justify-center gap-1 border-t px-6 py-4 text-left even:border-l data-[active=true]:bg-muted/50 sm:border-t-0 sm:border-l sm:px-8 sm:py-6"
                onClick={() => setActiveChart(chart)}
              >
                <span className="text-xs text-muted-foreground">
                  {chartConfig[chart].label}
                </span>
                <span className="text-lg leading-none font-bold sm:text-3xl">
                  {total[key as keyof typeof total].toLocaleString()}
                </span>
              </button>
            )
          })}
        </div>
      </CardHeader>
      <CardContent className="px-2 sm:p-6">
        <ChartContainer
          config={chartConfig}
          className="aspect-auto h-[250px] w-full"
        >
          <LineChart
            accessibilityLayer
            data={chartData}
            margin={{
              left: 12,
              right: 12,
            }}
          >
            <CartesianGrid vertical={false} />
            <XAxis
              dataKey="date"
              tickLine={false}
              axisLine={false}
              tickMargin={8}
              minTickGap={32}
              tickFormatter={(value) => {
                const date = new Date(value)
                return date.toLocaleDateString("en-US", {
                  month: "short",
                  day: "numeric",
                })
              }}
            />
            <ChartTooltip
              content={
                <ChartTooltipContent
                  className="w-[150px]"
                  nameKey="views"
                  labelFormatter={(value) => {
                    return new Date(value).toLocaleDateString("en-US", {
                      month: "short",
                      day: "numeric",
                      year: "numeric",
                    })
                  }}
                />
              }
            />
            <Line
              dataKey={activeChart}
              type="monotone"
              stroke={`var(--color-${activeChart})`}
              strokeWidth={2}
              dot={false}
            />
          </LineChart>
        </ChartContainer>
      </CardContent>
    </Card>
  )
}
