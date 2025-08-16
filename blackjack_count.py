import numpy as np

# Card values: Ace = 11 (can be adjusted), Face cards = 10, others as per number
CARDS = {
    'A': 11, '2': 2, '3': 3, '4': 4, '5': 5, '6': 6,
    '7': 7, '8': 8, '9': 9, 'T': 10, 'J': 10, 'Q': 10, 'K': 10
}

class BlackjackCountEnv:
    """
    Blackjack environment with card counting.
    State includes:
    - Player's hand value
    - Dealer's visible card
    - Whether player has a usable Ace
    - Number of Aces seen
    - Number of 10-value cards seen
    """

    def __init__(self, num_decks):
        # Shuffle threshold (cards remaining before reshuffle)
        self.shuffle_card = np.random.choice(range(30, 80))
        self.num_decks = num_decks
        self.deck = self.make_deck(num_decks)
        
        self.player_hand = []
        self.dealer_hand = []
        
        # Counters for card counting strategy
        self.aces_seen = 0
        self.tens_seen = 0

    def play(self):
        """
        Start a new game round.
        Returns:
            state: [player_sum, dealer_up_card_value, usable_ace, aces_seen, tens_seen]
            reward: always 0 at start
            done: False
        """
        self.deal()
        
        # Update card counts based on initial deal
        self.aces_seen += self.player_hand.count('A') + (self.dealer_hand[0] == 'A')
        self.tens_seen += (
            self.player_hand.count('T') + self.player_hand.count('J') +
            self.player_hand.count('Q') + self.player_hand.count('K') +
            (self.dealer_hand[0] in ['T', 'J', 'Q', 'K'])
        )

        return [
            self.eval_hand(self.player_hand),
            CARDS[self.dealer_hand[0]],
            self.usable_ace(self.player_hand),
            self.aces_seen,
            self.tens_seen
        ], 0, False

    def step(self, action):
        """
        Take an action in the environment.
        Args:
            action (int): 0 = Hit, 1 = Stand
        Returns:
            state, reward, done
        """
        # Player hits
        if action == 0:
            drawn = self.draw()
            if drawn == 'A':
                self.aces_seen += 1
            elif drawn in ['T', 'J', 'Q', 'K']:
                self.tens_seen += 1
            self.player_hand.append(drawn)

            if self.eval_hand(self.player_hand) > 21:
                # Player bust
                return [
                    self.eval_hand(self.player_hand),
                    CARDS[self.dealer_hand[0]],
                    self.usable_ace(self.player_hand),
                    self.aces_seen,
                    self.tens_seen
                ], -1, True

            else:
                return [
                    self.eval_hand(self.player_hand),
                    CARDS[self.dealer_hand[0]],
                    self.usable_ace(self.player_hand),
                    self.aces_seen,
                    self.tens_seen
                ], 0, False
       
        # Player stands — dealer's turn
        if self.dealer_hand[1] == 'A':
            self.aces_seen += 1
        elif self.dealer_hand[1] in ['T', 'J', 'Q', 'K']:
            self.tens_seen += 1

        while self.eval_hand(self.dealer_hand) < 17:
            drawn = self.draw()
            if drawn == 'A':
                self.aces_seen += 1
            elif drawn in ['T', 'J', 'Q', 'K']:
                self.tens_seen += 1
            self.dealer_hand.append(drawn)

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
        """Check if the player has a usable Ace (counts as 11 without busting)."""
        count = sum(1 for card in hand if card == 'A')
        val = sum(CARDS[card] for card in hand)
        while count > 0:
            val -= 10
            count -= 1
        return 'A' in hand and val <= 11

    def deal(self):
        """Deal two cards to both player and dealer."""
        self.player_hand = []
        self.dealer_hand = []

        if len(self.deck) < self.shuffle_card:
            # Reshuffle
            self.deck = self.make_deck(self.num_decks)
            self.aces_seen = 0
            self.tens_seen = 0

        self.player_hand.append(self.draw())
        self.dealer_hand.append(self.draw())
        self.player_hand.append(self.draw())
        self.dealer_hand.append(self.draw())

    def draw(self):
        """Draw a random card from the deck."""
        drawn = np.random.choice(self.deck)
        self.deck.remove(drawn)
        return drawn
    
    def eval_hand(self, hand):
        """Calculate total hand value, adjusting Aces if necessary."""
        val = sum(CARDS[card] for card in hand)
        num_aces = 0

        while val > 21 and 'A' in hand:
            num_aces += 1
            hand.remove('A')
            val -= 10
        
        for _ in range(num_aces):
            hand.append('A')

        return val

    def make_deck(self, num_decks):
        """Create a shoe with multiple decks."""
        deck = []
        for _ in range(num_decks):
            for _ in range(4):  # suits
                for card in CARDS.keys():
                    deck.append(card)
        return deck

    def _final_state(self, reward):
        """Return the final state after game ends."""
        return [
            self.eval_hand(self.player_hand),
            CARDS[self.dealer_hand[0]],
            self.usable_ace(self.player_hand),
            self.aces_seen,
            self.tens_seen
        ], reward, True
