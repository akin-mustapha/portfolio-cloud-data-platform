// import { useState } from 'react'
import './App.css'
// import { ChartLineInteractive } from './components/chart-line-interactive'
import { AppSidebar } from "@/components/app-sidebar"
// import { ChartAreaInteractive } from "@/components/chart-area-interactive"
import { AccountSummaryPage } from "@/pages/account_summary/account-summary"
// import { ChartRadialStacked } from "@/components/chart-radial-stacked"
// import {
//   Breadcrumb,
//   BreadcrumbItem,
//   BreadcrumbLink,
//   BreadcrumbList,
//   BreadcrumbPage,
//   BreadcrumbSeparator,
// } from "@/components/ui/breadcrumb"
// import { Separator } from "@/components/ui/separator"
import {
  SidebarInset,
  SidebarProvider,
  // SidebarTrigger,
} from "@/components/ui/sidebar"


function App() {
  return (
    <>
    <SidebarProvider>
      <AppSidebar />
      <SidebarInset>
        <header className="flex h-16 shrink-0 items-center gap-2 border-b px-4">
          <div>Filter</div>
        </header>
        <div>
          <AccountSummaryPage />  
        </div>
        <section>
        </section>
      </SidebarInset>
    </SidebarProvider>
    </>
  )
}

export default App
