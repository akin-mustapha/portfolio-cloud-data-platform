// import { UserQuery } from "@tanstack/react-query";  
import { getPortfolioSummary } from "./api";
import { toValueHistory } from "./presenter";


export async function presenterPortfolioValueHistory() {
  const portfolioSummary = await getPortfolioSummary();
  return toValueHistory(portfolioSummary);
} 


// export async function presenterPortfolioValueHistory() {
//   return UserQuery({
//     queryKey: ["portfolioSummary"],
//     queryFn: getPortfolioSummary,
    
//   });
// }