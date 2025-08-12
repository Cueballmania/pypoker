from src.cards import Deck
from src.evaluator import HandEvaluator

def main():
    print("Shuffle up and deal!")

    d = Deck()
    he7 = HandEvaluator(seven=True)

    player_one_hand = d.deal(2)
    player_two_hand = d.deal(2)

    print("Player 1 was dealt: ", [str(c) for c in player_one_hand])
    print("Player 2 was dealt: ", [str(c) for c in player_two_hand])

    flop = d.deal(3)

    print("The flop: ", [str(c) for c in flop])

    turn = d.draw()

    print("The Turn: ", [str(c) for c in turn])

    river = d.draw()

    print("The River: ", [str(c) for c in river])

    p1_cards = player_one_hand + flop + turn + river
    p2_cards = player_two_hand + flop + turn + river

    print("Player 1's playable cards are:", [str(c) for c in p1_cards])
    print("Player 2's playable cards are:", [str(c) for c in p2_cards])
    
    print("Player 1's hand is: ", he7.eval(p1_cards), he7.eval_class(p1_cards))
    print("Player 2's hand is: ", he7.eval(p2_cards), he7.eval_class(p2_cards))

    if he7.eval(p1_cards) < he7.eval(p2_cards):
        print("Player 1 wins")
    elif he7.eval(p2_cards) < he7.eval(p1_cards):
        print("Player 2 wins")
    else:
        print("Tie")

if __name__ == "__main__":
    main()
