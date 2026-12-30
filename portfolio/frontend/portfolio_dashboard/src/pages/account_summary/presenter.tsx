import type { PortfolioSummaryDTO } from "./api";

export function toValueHistory(dto: PortfolioSummaryDTO) {

  return dto.data.map(item => ({
    date: new Date(item.date),
    total_value: item.total_value,
    total_value_invested: item.total_value_investmented,
    realized_profit_loss: item.realized_profit_loss,
  }))

}
