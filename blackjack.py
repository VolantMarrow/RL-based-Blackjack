import numpy as np

# Card values: Ace = 11 (can be adjusted later), Face cards = 10, others as per number
CARDS = {
    'A': 11, '2': 2, '3': 3, '4': 4, '5': 5, '6': 6,
    '7': 7, '8': 8, '9': 9, 'T': 10, 'J': 10, 'Q': 10, 'K': 10
}

class Blackjack():
    
    def __init__(self):
        # Number of cards left in deck before reshuffling
        self.shuffle_card = np.random.choice(range(30, 80))
        self.actions = 2  # 0 = Hit, 1 = Stand
        self.deck = self.make_deck()
        self.player_hand = []
        self.dealer_hand = []

    def play(self):
        """Run a single round of blackjack in interactive mode."""
        self.deal()
        print(f"Your Hand: {self.player_hand}")
        print(f"Dealer Hand: [{self.dealer_hand[0]}, '?']")

        # Player turn
        while self.eval_hand(self.player_hand) <= 21:
            action = input("Choose your action - Hit(0) or Stand(1): ")
            if action == '1':
                print("You chose to STAND.")
                break
            
            self.player_hand.append(self.draw())
            print("You HIT and drew a card.")
            print(f"Your Hand: {self.player_hand}")
            print(f"Dealer Hand: [{self.dealer_hand[0]}, '?']")

        # Player busts
        if self.eval_hand(self.player_hand) > 21:
            print("BUST! You exceeded 21.")
            print(f"Your Hand: {self.player_hand}")
            print(f"Dealer Hand: {self.dealer_hand}")
            self._reset_hands()
            return -1

        # Dealer turn
        print(f"Your Hand: {self.player_hand}")
        print(f"Dealer Hand: {self.dealer_hand}")
        while self.eval_hand(self.dealer_hand) < 17:
            print("Dealer DRAWS a card.")
            self.dealer_hand.append(self.draw())
            print(f"Dealer Hand: {self.dealer_hand}")

        # Dealer busts
        if self.eval_hand(self.dealer_hand) > 21:
            print("Dealer BUSTS! You win.")
            print(f"Your Hand: {self.player_hand}")
            print(f"Dealer Hand: {self.dealer_hand}")
            self._reset_hands()
            return 1

        # Compare final scores
        if self.eval_hand(self.player_hand) > self.eval_hand(self.dealer_hand):
            print("You WIN! Your score beats the dealer.")
            print(f"Your Hand: {self.player_hand}")
            print(f"Dealer Hand: {self.dealer_hand}")
            self._reset_hands()
            return 1
        
        elif self.eval_hand(self.player_hand) < self.eval_hand(self.dealer_hand):
            print("You LOSE. Dealer has the higher score.")
            print(f"Your Hand: {self.player_hand}")
            print(f"Dealer Hand: {self.dealer_hand}")
            self._reset_hands()
            return -1
        
        else:
            print("It's a TIE!")
            print(f"Your Hand: {self.player_hand}")
            print(f"Dealer Hand: {self.dealer_hand}")
            self._reset_hands()
            return 0

    def deal(self):
        """Deal two cards to player and dealer."""
        if len(self.deck) < self.shuffle_card:
            self.deck = self.make_deck()

        self.player_hand.append(self.draw())
        self.dealer_hand.append(self.draw())
        self.player_hand.append(self.draw())
        self.dealer_hand.append(self.draw())

    def draw(self):
        """Draw a single card from the deck."""
        drawn = np.random.choice(self.deck)
        self.deck.remove(drawn)
        return drawn
    
    def eval_hand(self, hand):
        """Evaluate hand total, adjusting Ace value if needed."""
        val = sum(CARDS[card] for card in hand)
        num_aces = 0

        # Adjust Aces from 11 to 1 if bust
        while val > 21 and 'A' in hand:
            num_aces += 1
            hand.remove('A')
            val -= 10
        
        # Restore Aces after evaluation
        for _ in range(num_aces):
            hand.append('A')

        return val

    def make_deck(self):
        """Create a fresh deck of cards (3 combined decks)."""
        deck = []
        for deck_num in range(3):
            for suit in range(4):
                for card in CARDS.keys():
                    deck.append(card)
        return deck

    def _reset_hands(self):
        """Reset hands after each game."""
        self.player_hand = []
        self.dealer_hand = []


# Run a game
Blackjack().play()
