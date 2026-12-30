import client from "@/api/client";

export type PortfolioSummaryDTO = {
  portfolioValueHistory: {
    date: string;
    value: number;
  }[];
};

export async function getPortfolioSummary() {
  try {
    const data = await client.get<PortfolioSummaryDTO>("/portfolio/summary");
    return data;
    
  } catch (error) {
    console.error("Error fetching portfolio data:", error);
    throw error;
  }
}
