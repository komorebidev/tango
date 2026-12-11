import type * as React from 'react';

export type DeckColor = 'sakura' | 'lilac' | 'lime' | 'cobalt' | 'tangerine';
export type IconName = 'arrow-left' | 'arrow-right' | 'book' | 'search' | 'plus' | 'speaker' | 'home' | 'bulb' | 'repeat' | 'bookmark' | 'chevron-down';

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'outline' | 'ghost';
  size?: 'md' | 'sm';
  icon?: IconName;
  iconRight?: IconName;
  block?: boolean;
}
export declare function Button(props: ButtonProps): React.ReactElement;

export interface ChipProps { tone?: 'soft' | 'muted'; children?: React.ReactNode; className?: string }
export declare function Chip(props: ChipProps): React.ReactElement;

export interface IconProps { name: IconName; size?: number; label?: string; className?: string }
export declare function Icon(props: IconProps): React.ReactElement;

export interface Deck { id: string; title: string; color?: DeckColor; level?: string; count?: number; percent?: number }
export interface DeckCardProps { title: string; color?: DeckColor; level?: string; count?: number; percent?: number; onOpen?: () => void; className?: string; style?: React.CSSProperties }
export declare function DeckCard(props: DeckCardProps): React.ReactElement;

export interface DeckStackProps { decks: Deck[]; onOpen?: (deck: Deck) => void }
export declare function DeckStack(props: DeckStackProps): React.ReactElement;

export interface DeckMenuProps { decks: Deck[]; activeId?: string; onSelect?: (deck: Deck) => void }
export declare function DeckMenu(props: DeckMenuProps): React.ReactElement;

export interface FlashcardProps {
  word: string;
  reading?: string;
  meaning?: string;
  example?: { ja: string; en?: string };
  revealed?: boolean;
  prompt?: string;
  stacked?: boolean;
  onFlip?: () => void;
  onSpeak?: () => void;
}
export declare function Flashcard(props: FlashcardProps): React.ReactElement;

export interface AnswerBarProps { onMissed?: () => void; onRemembered?: () => void; disabled?: boolean; hint?: string | false }
export declare function AnswerBar(props: AnswerBarProps): React.ReactElement;

export interface Level { size: number; name: string; recommended?: boolean }
export interface LevelPickerProps { value?: number; onChange?: (size: number) => void; levels?: Level[] }
export declare function LevelPicker(props: LevelPickerProps): React.ReactElement;

export interface ProgressBarProps { round?: number; done: number; total: number }
export declare function ProgressBar(props: ProgressBarProps): React.ReactElement;

export interface StatTileProps { value: React.ReactNode; label: string; hero?: boolean }
export declare function StatTile(props: StatTileProps): React.ReactElement;

export interface HintPanelProps { title?: string; status?: string; actions?: React.ReactNode; children?: React.ReactNode }
export declare function HintPanel(props: HintPanelProps): React.ReactElement;

export interface Tab { id: string; label: string; icon: IconName }
export interface TabBarProps { tabs?: Tab[]; active?: string; onChange?: (id: string) => void }
export declare function TabBar(props: TabBarProps): React.ReactElement;

declare global {
  interface Window {
    Tango: {
      Button: typeof Button; Chip: typeof Chip; Icon: typeof Icon; DeckCard: typeof DeckCard; DeckStack: typeof DeckStack;
      DeckMenu: typeof DeckMenu; Flashcard: typeof Flashcard; AnswerBar: typeof AnswerBar; LevelPicker: typeof LevelPicker;
      ProgressBar: typeof ProgressBar; StatTile: typeof StatTile; HintPanel: typeof HintPanel; TabBar: typeof TabBar;
    };
  }
}
