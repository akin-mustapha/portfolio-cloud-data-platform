
import { ChartAreaInteractive } from "@/components/chart-area-interactive"
import { useEffect, useState} from "react";
import {presenterPortfolioValueHistory} from "./controller";

import { SectionCards } from "@/components/section-card";
import { ChartBarMixed } from "@/components/chart-bar-mixed"
import { ChartRadarDots } from '@/components/chart-radar-dots';
import { ChartPieInteractive } from '@/components/chart-pie-interactive';

export interface PortfolioDataPoint {
  data: string;
  total_value: number;
  total_value_invested: number;
}

export type PortfolioChartData = PortfolioDataPoint []

const data = await presenterPortfolioValueHistory();


export function AccountSummaryPage() {

  const [chartData, setChartData] = useState<PortfolioChartData>([]);

  useEffect(() => {
    // fetch("/api/portfolio/summary")
    //   .then((res) => res.json())
    //   .then((json: PortfolioChartData) => setChartData(json));

    setChartData(data);

  }, []);

    return (
      <div className="flex flex-1 flex-col gap-4 p-4">
        <div className="grid auto-rows-min gap-4 md:grid-cols-1">
          <SectionCards data={chartData}/>
        </div>
        <div className="flex flex-col gap-4">
          <h1 className="text-2xl font-bold">Account Summary</h1>
          <ChartAreaInteractive data={chartData}/>
      </div>

      <div className="grid auto-rows-min gap-4 md:grid-cols-3">
        <ChartPieInteractive />
        <ChartPieInteractive />
        <ChartRadarDots />
      </div>
      <div className="grid auto-rows-min gap-4 md:grid-cols-2">
        <ChartBarMixed />
        <ChartBarMixed />
      </div>
      </div>
  )
}