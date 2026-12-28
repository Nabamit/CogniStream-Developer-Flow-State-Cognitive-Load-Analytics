import { Tab, TabGroup, TabList } from "@tremor/react";
import { useState } from "react";
import Live from "./Live";
import Report from "./Report";

export default function App() {
  const [tab, setTab] = useState(0);

  return (
    <main className="mx-auto max-w-6xl space-y-6 px-4 py-8 sm:px-6">
      <header className="flex flex-wrap items-center justify-between gap-4">
        <h1 className="text-2xl font-semibold">CogniStream</h1>
        <TabGroup index={tab} onIndexChange={setTab} className="w-auto">
          <TabList variant="solid">
            <Tab>Live</Tab>
            <Tab>Real-data report</Tab>
          </TabList>
        </TabGroup>
      </header>
      {tab === 0 ? <Live /> : <Report />}
    </main>
  );
}
