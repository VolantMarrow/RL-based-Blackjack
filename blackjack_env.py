import numpy as np

# Card values: Ace = 11 (can adjust for busts), Face cards = 10
CARDS = {
    'A': 11, '2': 2, '3': 3, '4': 4, '5': 5, '6': 6,
    '7': 7, '8': 8, '9': 9, 'T': 10, 'J': 10, 'Q': 10, 'K': 10
}

class BlackjackEnv:
    """
    Simple Blackjack environment for reinforcement learning.
    State includes:
    - Player's hand value
    - Dealer's visible card value
    - Whether player has a usable Ace
    """

    def __init__(self):
        # Shuffle threshold — reshuffle when deck gets low
        self.shuffle_card = np.random.choice(range(30, 80))
        self.deck = self.make_deck()
        self.player_hand = []
        self.dealer_hand = []

    def play(self):
        """
        Start a new game round.
        Returns:
            state: [player_sum, dealer_up_card_value, usable_ace]
            reward: always 0 at start
            done: False
        """
        self.deal()
        return [
            self.eval_hand(self.player_hand),
            CARDS[self.dealer_hand[0]],
            self.usable_ace(self.player_hand)
        ], 0, False

    def step(self, action):
        """
        Take an action in the game.
        Args:
            action (int): 0 = Hit, 1 = Stand
        Returns:
            state, reward, done
        """
        # Player hits
        if action == 0:
            self.player_hand.append(self.draw())

            if self.eval_hand(self.player_hand) > 21:
                # Player bust
                return [
                    self.eval_hand(self.player_hand),
                    CARDS[self.dealer_hand[0]],
                    self.usable_ace(self.player_hand)
                ], -1, True
            else:
                return [
                    self.eval_hand(self.player_hand),
                    CARDS[self.dealer_hand[0]],
                    self.usable_ace(self.player_hand)
                ], 0, False
       
        # Player stands — dealer plays
        while self.eval_hand(self.dealer_hand) < 17:
            self.dealer_hand.append(self.draw())

        # Determine outcome
        if self.eval_hand(self.dealer_hand) > 21:
            return self._final_state(1)
        
        if self.eval_hand(self.player_hand) > self.eval_hand(self.dealer_hand):
            return self._final_state(1)
        
        elif self.eval_hand(self.player_hand) < self.eval_hand(self.dealer_hand):
            return self._final_state(-1)
        
        else:
            return self._final_state(0)

    def usable_ace(self, hand):
        """Check if hand has a usable Ace (counts as 11 without busting)."""
        count = sum(1 for card in hand if card == 'A')
        val = sum(CARDS[card] for card in hand)
        while count > 0:
            val -= 10
            count -= 1
        return 'A' in hand and val <= 11

    def deal(self):
        """Deal initial two cards to both player and dealer."""
        self.player_hand = []
        self.dealer_hand = []

        if len(self.deck) < self.shuffle_card:
            self.deck = self.make_deck()

        self.player_hand.append(self.draw())
        self.dealer_hand.append(self.draw())
        self.player_hand.append(self.draw())
        self.dealer_hand.append(self.draw())

    def draw(self):
        """Draw one random card from the deck."""
        drawn = np.random.choice(self.deck)
        self.deck.remove(drawn)
        return drawn
    
    def eval_hand(self, hand):
        """Calculate total value of a hand, adjusting for Aces if over 21."""
        val = sum(CARDS[card] for card in hand)
        num_aces = 0

        while val > 21 and 'A' in hand:
            num_aces += 1
            hand.remove('A')
            val -= 10
        
        for _ in range(num_aces):
            hand.append('A')

        return val

    def make_deck(self):
        """Create a shoe of 3 decks."""
        deck = []
        for _ in range(3):
            for _ in range(4):  # suits
                for card in CARDS.keys():
                    deck.append(card)
        return deck

    def _final_state(self, reward):
        """Return final state after game ends."""
        return [
            self.eval_hand(self.player_hand),
            CARDS[self.dealer_hand[0]],
            self.usable_ace(self.player_hand)
        ], reward, True
