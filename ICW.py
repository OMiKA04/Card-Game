import random
import sys
import os
from datetime import datetime

def create_deck():
    """Create a standard deck with 52 cards + 2 jokers"""
    suits = ['♠', '♥', '♦', '♣']
    values = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
    
    deck = []
    for suit in suits:
        for value in values:
            deck.append({'value': value, 'suit': suit})
    
    # Add 2 jokers
    deck.append({'value': 'Joker', 'suit': '♥'})
    deck.append({'value': 'Joker', 'suit': '♠'})
    
    return deck

def shuffle_deck(deck):
    """Shuffle the deck"""
    random.shuffle(deck)
    return deck

def compare_cards(card1, card2):
    """Compare two cards and return the winner based only on card value (not suit)"""
    values_order = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A', 'Joker']
    return values_order.index(card1['value']) - values_order.index(card2['value'])

def distribute_cards(deck):
    """Distribute cards evenly to two players (27 cards each)"""
    return deck[:27], deck[27:54]

def handle_war(human_deck, pc_deck, war_pile, battles):
    """Handle a war situation according to the rules in the image"""
    # Add the first 3 face-down cards from each player
    for _ in range(3):
        # Check if either player doesn't have enough cards for war
        if not human_deck or not pc_deck:
            # Determine winner based on remaining cards
            if len(human_deck) > len(pc_deck):
                return "H", war_pile + human_deck + pc_deck, battles
            else:
                return "P", war_pile + human_deck + pc_deck, battles
        
        h_card = human_deck.pop(0)
        p_card = pc_deck.pop(0)
        
        war_pile.extend([h_card, p_card])
        battles.append((h_card, p_card, "WAR-DOWN"))
    
    # Fourth card is face-up for comparison
    if not human_deck or not pc_deck:
        # If either player runs out of cards before the 4th card
        if len(human_deck) > len(pc_deck):
            return "H", war_pile, battles
        else:
            return "P", war_pile, battles
    
    h_card = human_deck.pop(0)
    p_card = pc_deck.pop(0)
    war_pile.extend([h_card, p_card])
    
    # Record the face-up war cards
    battles.append((h_card, p_card, "WAR-UP"))
    
    # Compare the 4th cards
    result = compare_cards(h_card, p_card)
    
    if result > 0:  # Human wins
        return "H", war_pile, battles
    elif result < 0:  # PC wins
        return "P", war_pile, battles
    else:  # Another war - continue with higher 4th card
        return handle_war(human_deck, pc_deck, war_pile, battles)

def play_game(rounds=1):
    """Play the War card game for the specified number of rounds"""
    # Create and shuffle the deck
    deck = create_deck()
    shuffled_deck = shuffle_deck(deck)
    
    all_battles = []
    round_results = []
    
    # Play the specified number of rounds
    for round_num in range(1, rounds + 1):
        # Re-shuffle and distribute cards at the start of each round
        shuffled_deck = shuffle_deck(shuffled_deck)
        human_deck, pc_deck = distribute_cards(shuffled_deck)
        
        human_won = []
        pc_won = []
        wars = 0
        battles = []
        
        # Play until one deck is empty or max plays (to prevent infinite loops)
        max_plays = 200
        play_count = 0
        
        while human_deck and pc_deck and play_count < max_plays:
            play_count += 1
            
            # Each player draws one card
            h_card = human_deck.pop(0)
            p_card = pc_deck.pop(0)
            
            # Compare cards (ignoring suits)
            result = compare_cards(h_card, p_card)
            
            if result > 0:  # Human wins
                human_won.extend([h_card, p_card])
                battles.append((h_card, p_card, "H"))
            elif result < 0:  # PC wins
                pc_won.extend([h_card, p_card])
                battles.append((h_card, p_card, "P"))
            else:  # War - same value cards
                wars += 1
                battles.append((h_card, p_card, "WAR"))
                
                # Start war with the tied cards
                war_pile = [h_card, p_card]
                war_winner, won_cards, war_battles = handle_war(human_deck, pc_deck, war_pile, [])
                
                # Add the war battles to our battle history
                battles.extend(war_battles)
                
                if war_winner == "H":
                    human_won.extend(won_cards)
                else:
                    pc_won.extend(won_cards)
                
                # If either player ran out of cards during war
                if not human_deck or not pc_deck:
                    break
        
        # Determine round winner based on card count
        h_total = len(human_won)
        p_total = len(pc_won)
        
        round_winner = "PC" if p_total > h_total else "Human" if h_total > p_total else "Tie"
        
        round_results.append({
            'round': round_num,
            'human': h_total,
            'pc': p_total,
            'wars': wars,
            'winner': round_winner
        })
        
        all_battles.append(battles)
        
        # Update the deck for next round if multiple rounds are being played
        if round_num < rounds:
            shuffled_deck = human_won + pc_won
    
    # Determine the overall winner based on the last round
    last_round = round_results[-1]
    h_final = last_round['human']
    p_final = last_round['pc']
    
    winner = "PC won the game!" if p_final > h_final else \
             "Human won the game!" if h_final > p_final else \
             "The game is a tie!"
    
    total_wars = sum(r['wars'] for r in round_results)
    
    return {
        'rounds': rounds,
        'human': h_final,
        'pc': p_final,
        'wars': total_wars,
        'winner': winner,
        'round_results': round_results,
        'all_battles': all_battles
    }

def format_game_output(results):
    """Format game results as a string in the same format as the text file"""
    now = datetime.now()
    output = []
    
    output.append(f"Date : {now.strftime('%Y-%m-%d')}")
    output.append(f"Time : {now.strftime('%H:%M')}")
    output.append("")
    output.append(f"Total Rounds : {results['rounds']}")
    output.append("")
    
    for round_num, battles in enumerate(results['all_battles'], 1):
        output.append(f"Round {round_num} results")
        output.append("-------------------------")
        output.append("No : Hum vs PC - Winner")
        
        battle_count = 0
        for i, (h_card, p_card, winner) in enumerate(battles, 1):
            # Skip face-down war cards in the simplified output format
            if winner == "WAR-DOWN":
                continue
            
            battle_count += 1
            h = f"{h_card['value']}{h_card['suit']}"
            p = f"{p_card['value']}{p_card['suit']}"
            
            # Format according to the image example
            winner_display = winner
            if winner == "WAR-UP":
                winner_display = "WAR"
            
            output.append(f"{battle_count} : {h} vs {p} - {winner_display}")
        
        # Add dots as spacers (matching the image format)
        output.append(".")
        output.append(".")
        output.append(".")
        output.append("")
    
    # Final results - matching image format exactly
    output.append(f"PC card count {results['pc']}")
    output.append(f"Human card count {results['human']}")
    output.append(f"War count {results['wars']}")
    output.append("")
    output.append(f"{results['winner']}")
    
    return "\n".join(output)

def save_text_results(results, unique_id):
    """Save results as plain text file with exact formatting from screenshot"""
    filename = f"war_game_{unique_id}.txt"
    
    # Get the formatted output
    formatted_output = format_game_output(results)
    
    # Write to file
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(formatted_output)
    
    return filename

def save_html_results(results, unique_id):
    """Save results as HTML with styled output"""
    now = datetime.now()
    filename = f"war_game_{unique_id}.html"
    
    # Start building HTML content
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>War Card Game - {now.strftime('%Y-%m-%d')}</title>
    <style>
        body {{
            font-family: monospace;
            line-height: 1.2;
            margin: 20px;
            background-color: #f5f5f5;
            color: #000;
        }}
        .container {{
            max-width: 600px;
            margin: 0 auto;
            background-color: white;
            padding: 20px;
            box-shadow: 0 0 10px rgba(0,0,0,0.1);
            white-space: pre;
        }}
        .hearts, .diamonds {{
            color: red;
        }}
        .war {{
            font-weight: bold;
        }}
        .winner {{
            font-weight: bold;
        }}
    </style>
</head>
<body>
    <div class="container">
Date : {now.strftime('%Y-%m-%d')}
Time : {now.strftime('%H:%M')}

Total Rounds : {results['rounds']}

"""
    
    # Add round results
    for round_num, battles in enumerate(results['all_battles'], 1):
        html_content += f"""Round {round_num} results
-------------------------
No : Hum vs PC - Winner
"""
        
        battle_count = 0
        for i, (h_card, p_card, winner) in enumerate(battles, 1):
            # Skip face-down war cards in the output
            if winner == "WAR-DOWN":
                continue
                
            battle_count += 1
            
            # Format cards with color based on suit
            h_colored = style_card_html(h_card)
            p_colored = style_card_html(p_card)
            
            # Format winner
            winner_display = winner
            if winner == "WAR-UP":
                winner_display = '<span class="war">WAR</span>'
            
            html_content += f"""{battle_count} : {h_colored} vs {p_colored} - {winner_display}
"""
        
        # Add spacer dots
        html_content += """.\n.\n.\n
"""
    
    # Add final results
    html_content += f"""PC card count {results['pc']}
Human card count {results['human']}
War count {results['wars']}

<span class="winner">{results['winner']}</span>
"""
    
    # Close HTML tags
    html_content += """    </div>
</body>
</html>"""
    
    # Write HTML file
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    return filename

def style_card_html(card):
    """Apply styling to cards based on suit for HTML output"""
    card_str = f"{card['value']}{card['suit']}"
    
    if card['suit'] == '♥' or card['suit'] == '♦':
        return f'<span class="hearts">{card_str}</span>'
    return card_str

def parse_command_line():
    """Parse command line arguments"""
    # Default values
    rounds = 1
    
    # Check for command line arguments
    if len(sys.argv) > 1:
        arg = sys.argv[1].lower()
        
        # Check for both formats: with and without space
        if arg in ["war", "war1", "war 1"]:
            rounds = 1
        elif arg in ["war2", "war 2"]:
            rounds = 2
        elif arg in ["war3", "war 3"]:
            rounds = 3
        elif arg in ["war4", "war 4"]:
            rounds = 4
        elif arg in ["war5", "war 5"]:
            rounds = 5
        elif arg.isdigit():
            # If just a number is passed
            rounds = min(max(1, int(arg)), 5)
        else:
            print("Invalid input. Using default (1 round).")
    
    return rounds

def main():
    """Main function to run the War card game"""
    print("\n=== WAR CARD GAME ===")
    
    # Get number of rounds from command line
    rounds = parse_command_line()
    
    # Allow user to input from keyboard if no command line args
    if len(sys.argv) <= 1:
        try:
            user_input = input("Enter 'War' followed by a number (1-5) to start the game: ").strip().lower()
            
            # Check for both formats: with and without space
            if user_input in ["war", "war1", "war 1"]:
                rounds = 1
            elif user_input in ["war2", "war 2"]:
                rounds = 2
            elif user_input in ["war3", "war 3"]:
                rounds = 3
            elif user_input in ["war4", "war 4"]:
                rounds = 4
            elif user_input in ["war5", "war 5"]:
                rounds = 5
            else:
                print("Invalid input. Using default (1 round).")
        except Exception as e:
            print(f"Error with input: {e}")
            print("Using default (1 round).")
    
    print(f"\nStarting War game ({rounds} round{'s' if rounds > 1 else ''})...")
    
    # Play the game
    game = play_game(rounds)
    
    # Generate a unique ID for the files
    unique_id = f"{datetime.now().strftime('%Y%m%d%H%M')}_{random.randint(1000, 9999)}"
    
    # Save results to files
    text_file = save_text_results(game, unique_id)
    html_file = save_html_results(game, unique_id)
    
    # Print the formatted output to terminal
    print("\n" + format_game_output(game))
    
    print(f"\nResults saved to:")
    print(f"- Text file: {os.path.abspath(text_file)}")
    print(f"- HTML file: {os.path.abspath(html_file)}")
    
    # Add a pause at the end to prevent command window from closing
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\nAn error occurred: {str(e)}")
        input("\nPress Enter to exit...")
