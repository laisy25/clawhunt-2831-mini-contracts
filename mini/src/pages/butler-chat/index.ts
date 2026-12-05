import { apiGet, apiPost, toastError } from '../../api/client';
import type { ButlerChat, ButlerMessage, ButlerCard } from '../../types/api';
export interface ChatVM {
  conversationId: string;
  bubbles: Array<{
    id: string;
    mine: boolean;
    system: boolean;
    text: string;
    time: string;
    cardTitle: string;
    cardUrl: string;
  }>;
  quickReplies: string[];
  hasMore: boolean;
}

export function buildButlerCard(card: ButlerCard): { title: string; url: string } {
  return { title: card.title, url: card.action_url };
}

export function buildChatVM(chat: ButlerChat): ChatVM {
  const messages: ButlerMessage[] = chat.messages;
  return {
    conversationId: chat.conversation_id,
    bubbles: messages.map((message: ButlerMessage) => {
      const bubbleCard = message.card ? buildButlerCard(message.card) : null;
      return {
        id: message.id,
        mine: message.role === 'member',
        system: message.kind === 'system',
        text: message.text,
        time: message.created_at,
        cardTitle: bubbleCard ? bubbleCard.title : '',
        cardUrl: bubbleCard ? bubbleCard.url : '',
      };
    }),
    quickReplies: chat.quick_replies,
    hasMore: chat.has_more,
  };
}

Page({
  data: { vm: null as ChatVM | null, draft: '' },
  async onLoad(query: Record<string, string>) {
    try {
      const res: ButlerChat = await apiGet<ButlerChat>('/api/mini/butler/messages', {
        conversation_id: query.conversationId || 'conv-2831-0001',
        after_seq: 0,
      });
      this.setData({ vm: buildChatVM(res) });
    } catch (err) {
      toastError(err);
    }
  },
  onInput(event: { detail: { value: string } }) {
    this.setData({ draft: event.detail.value });
  },
  async onSend() {
    if (!this.data.draft) {
      return;
    }
    try {
      const sent = await apiPost<ButlerMessage>('/api/mini/butler/messages', {
        conversation_id: this.data.vm?.conversationId,
        text: this.data.draft,
      });
      const vm = this.data.vm;
      if (vm) {
        vm.bubbles.push({
          id: sent.id,
          mine: true,
          system: false,
          text: sent.text,
          time: sent.created_at,
          cardTitle: '',
          cardUrl: '',
        });
        this.setData({ vm, draft: '' });
      }
    } catch (err) {
      toastError(err);
    }
  },
});
