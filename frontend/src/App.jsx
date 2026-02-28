import { ChatKit, useChatKit } from "@openai/chatkit-react";

import { CHATKIT_API_URL, CHATKIT_DOMAIN_KEY } from "./lib/config";

function App() {
  const { control } = useChatKit({
    api: {
      url: CHATKIT_API_URL,
      domainKey: CHATKIT_DOMAIN_KEY
    },
    composer: {
      attachments: {
        enabled: false
      }
    }
  });

  return (
    <main className="app-shell">
      <header className="hero">
        <h1>Minimal Data Query Agent</h1>
        <p>Try: "Show enterprise healthcare customers active this month."</p>
      </header>
      <section className="chat-shell">
        <ChatKit control={control} className="chat-widget" />
      </section>
    </main>
  );
}

export default App;
