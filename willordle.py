#########
#imports#
#########

import tkinter
from tkinter import *
from tkinter import messagebox
import sqlite3
import time
import random

######################
#intilising databases#
######################

#makes the database
def database_initilise():

    global con
    global cur

    #makes the database
    con = sqlite3.connect("willordle.db")
    cur = con.cursor()

    #accounts table
    cur.execute("""CREATE TABLE IF NOT EXISTS accounts(
                userID INTEGER PRIMARY KEY,
                username TEXT NOT NULL,
                password TEXT NOT NULL
                )""")
    con.commit()

    #statstics table
    cur.execute("""CREATE TABLE IF NOT EXISTS statistics(
                statsID INTEGER PRIMARY KEY,
                userID INTEGER,
                winrate INTEGER NOT NULL,
                winstreak INTEGER NOT NULL,
                gamesplayed INTEGER NOT NULL,
                FOREIGN KEY(userID) REFERENCES accounts(userID)
                )""")
    con.commit()

    #attempts table
    cur.execute("""CREATE TABLE IF NOT EXISTS attempts(
                attemptsID INTEGER PRIMARY KEY,
                userID INTEGER,
                attempts1 INTEGER NOT NULL,
                attempts2 INTEGER NOT NULL,
                attempts3 INTEGER NOT NULL,
                attempts4 INTEGER NOT NULL,
                attempts5 INTEGER NOT NULL,
                attempts6 INTEGER NOT NULL,
                FOREIGN KEY(userID) REFERENCES accounts(userID)
                )""")
    con.commit()

#######
#class#
#######

#class for the box in willordle game
class character_box():

    #intilisation of the boxes
    def __init__(self, game, box_row, box_column):
        
        self.box = Frame(game, bg = "black", padx = 3, pady = 3)
        self.box.grid(row = box_row + 2, column = box_column, padx = 5, pady = 5)

        self.box_text =  Label(self.box, background = "#FFFDD0", text = "   ", font = ("arial", 50))
        self.box_text.pack(padx = 5, pady = 5)

    #changes the character and colour of a box
    def change_box(self, character, colour):

        self.box_text.configure(text = " " + character + " ")

        self.box.configure(bg = colour)

#class for keyboard (use for evaluation for after next year)
class keyboard_characters(character_box):

    #intilise keyboard_characters
    def __init__(self, game, box_row, box_column, box_columnspan):
        super(). __init__(game, box_row, box_column)

        self.keyboard_box = Frame(game, bg = "black", padx = 3, pady = 3)
        self.box.grid(row = box_row + 2, column = box_column, padx = 5, pady = 5, columnspan = box_columnspan)

        self.box_text =  Label(self.box, background = "#FFFDD0", text = "   ", font = ("arial", 50))
        self.box_text.pack(padx = 5, pady = 5)
        
        
############
#procudures#
############

#closes the program
def leave():
    quit()

#does nothing
def nothing():
    return

#checks if username already exists
def username_checker(username_list, username):

    try:
        begining = 0
        end = len(username_list) -1

        #binary search used to find if the username exists
        while begining <= end:
            
            mid = (begining + end)//2
            midpoint = str(username_list[mid])

            #removes parts of the string to make it identifiable with the username variable
            midpoint = midpoint.replace("(","")
            midpoint = midpoint.replace(")","")
            midpoint = midpoint.replace("'","")
            midpoint = midpoint.replace(",","")
            
            if midpoint > username:
                end = mid - 1
                
            elif midpoint < username:
                begining = mid + 1
                
            else:
                return False

        return True 

    #failsafe if the accounts table is empty
    except TypeError as error:
        return True

#creates the account
def make_account(username, password):

    global con
    global cur

    global active_username

    #makes an account
    cur.execute("INSERT INTO accounts (username, password) VALUES (?, ?)", (username, password,))
    userID = cur.lastrowid
    cur.execute("INSERT INTO statistics (userID, winrate, winstreak, gamesplayed) VALUES (?, 0, 0, 0)",(userID,))
    cur.execute("INSERT INTO attempts (userID, attempts1, attempts2, attempts3, attempts4, attempts5, attempts6) VALUES (?, 0, 0, 0, 0, 0, 0)", (userID,))
    con.commit()

    active_username = username

#changed the time number
def update(login, count, timer):
    count = count - 1
    timer.config(text = (count, "seconds"))
    login.update()
    time.sleep(1)
    if count != 0:
        update(login, count, timer)

#removes the time prompts
def hide_timer(confirm_lock, timer):
    confirm_lock.destroy()
    timer.destroy()

#locks the program
def lock(login):

    global attempt

    global login_button
    global goto_signup_button
    
    #lockscreen text
    confirm_lock = Label(login, text = "try again in:", bg = "#FFFDD0", font = ("arial", 25))
    timer = Label(login, text = "300 seconds", bg = "#FFFDD0", font = ("arial", 25))
    
    #pack
    confirm_lock.pack()
    timer.pack()

    #locks buttons
    login_button.config(state = tkinter.DISABLED)
    goto_signup_button.config(state = tkinter.DISABLED)
    login.bind("<Return>", lambda event: nothing())
    
    #locks for 5 minutes
    count = 300
    update(login, count, timer)
    hide_timer(confirm_lock, timer)
    attempt = 5

    #unlocks the locks
    login_button.config(state = tkinter.NORMAL)
    goto_signup_button.config(state = tkinter.NORMAL)
    login.bind("<Return>", lambda event: verify_data(username, password, login))
    
    login.mainloop()
    
#checks if account can be made for login
def verify_data(username, password, login):
    
    global con
    global cur
    
    global attempt
    global active_username

    username_checker = username.get()
    password_checker = password.get()

    cur.execute("""SELECT username, password
                    FROM accounts
                    WHERE username = ?""", (username_checker,))
    account_checker = cur.fetchone()

    #verifys the username and password
    if account_checker == "" or password_checker == "":
        messagebox.showerror("login error", "please fill in all details")
        
    elif account_checker == None:
        messagebox.showerror("login error", "username does not exist")
        attempt = attempt - 1
        password.delete(0, END)
        
    elif account_checker[0] != username_checker or account_checker[1] != password_checker:
        messagebox.showerror("login error", "username and password does not match")
        attempt = attempt - 1
        password.delete(0, END)

    else:
        active_username = username_checker
        homepage_window(login)

    if attempt == 0:
        messagebox.showerror("login failed too many times", "try again in 5 minutes")
        lock(login)
    
#checks if an account can be made for sign up
def check_data(username, password, confirm_password, sign):

    global con
    global cur

    global willordle_box

    #takes all variables within the inserts
    username_check = username.get()
    password_check = password.get()
    confirm_password_check = confirm_password.get()
    
    #fetches usernames and passwords from the accounts table
    cur.execute("""SELECT username
                    FROM accounts
                    ORDER BY username ASC""")
    username_list = cur.fetchall()

    #checks if password and confirm password matches
    if password_check != confirm_password_check:
        messagebox.showerror("sign up error", "password and confirm password doesn't match")
        password.delete(0, END)

    #presence check
    elif password_check == "" or username_check == "" or confirm_password_check == "":
        messagebox.showerror("sign up error", "please fill in all details")
        password.delete(0, END)

    #lengh check
    elif len(password_check) < 8:
        messagebox.showerror("sign up error", "password needs to be at least 8 characters long")
        password.delete(0, END)
        
    elif username_checker(username_list, username_check) == False:
        messagebox.showerror("sign up error", "username already exists")
        password.delete(0, END)
        
    else:
        make_account(username_check, password_check)
        homepage_window(sign)

#sets the difficuilty
def difficuilty_selector(difficulty, difficulty_window):

    global word_length
    
    try:
        word_length = difficulty.get()
    except AttributeError:
        word_length = difficulty

    homepage_window(difficulty_window)

#checks if no symbols are used
def letter_check(checked_word):

    global word_length

    alphabet = ["a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k", "l", "m", "n", "o", "p", "q", "r", "s", "t", "u", "v", "w", "x", "y", "z"]
    letter_count = 0

    #checks the letters
    for x in range (word_length):
        for y in range(26):
            if checked_word[x] == alphabet[y] or checked_word[x] == alphabet[y].upper():
                letter_count = letter_count + 1
                if letter_count == word_length:
                    return True
    return False
    
#checks the words
def check_word(game, answer, submit):

    global selected_word_array
    global count_row

    global willordle_box
    global box_list

    global lives
    global win
    global attempts
    
    checked_word = answer.get()

    #checks the validity of the answer provided
    if checked_word == "":
        messagebox.showinfo("uh oh!", "theres nothing in the text box")
        return
    
    elif len(checked_word) != len(selected_word_array):
        messagebox.showinfo("uh oh!", "please provide a correct length word")
        return

    elif letter_check(checked_word) == False:
        messagebox.showinfo("uh oh!", "please provide letters that are actually in the alphabet")
        return

    #locks inputs
    submit.config(state = tkinter.DISABLED)
    answer.delete(0, END)
    game.bind("<Return>", lambda event: nothing())
    
    if count_row == 6:
        count_row = 0

    wincount = 0

    #identifys the state of the letter
    for x in range (len(selected_word_array)):

        found = False

        #checks if green    
        if checked_word[x].upper() == selected_word_array[x].upper():

            box_list[x][count_row].change_box(checked_word[x].upper(), "green")
            found = True
            wincount = wincount + 1

            #checks if user has won
            if wincount == len(selected_word_array):
                win = True
                messagebox.showinfo("game end", "you win!")
                results_screen_window(game, win)
                return

        #checks if orange    
        else:
            for y in range (len(selected_word_array)):
                if checked_word[x].upper() == selected_word_array[y].upper():
                    box_list[x][count_row].change_box(checked_word[x].upper(), "orange")
                    found = True
                    break
                
         #checks if grey       
        if found != True:
            box_list[x][count_row].change_box(checked_word[x].upper(), "gray")

        game.update()
        time.sleep(0.5)

    count_row = count_row + 1

    attempts = attempts + 1
    #lives count and checks if the user has lost or not
    lives = lives + 1
    if lives == 6:
        win = False
        messagebox.showinfo("game end", "you lost...")
        results_screen_window(game, win)
        return

    #unlocks inputs
    try:
        submit.config(state = tkinter.NORMAL)
        game.bind("<Return>", lambda event: check_word(game, answer, submit))
    except tkinter.TclError:
        return

#creates the willordle boxes
def willordle_box_intilisation(game):

    global selected_word_array
    global word_length

    global box_list

    global lives
    global attempts

    attempts = 1
    lives = 0
    
    #array of words
    if word_length == 4:
        words = ["bake", "word", "list", "four", "five", "nine", "good", "best", "cute", "zero", "huge", "cool", "tree", "race", "rice", "trex", "bung"]
    elif word_length == 5:
        words = ["among", "blind", "sheet", "crush", "relax", "drain", "label", "expel", "thump", "quake", "agree", "event", "limit", "argue", "sharp", "death", "hello"]
    else:
        words = ["search", "online", "people", "health", "should", "system", "policy", "number", "please", "rights", "public", "school", "review", "united", "centre", "saturn", "banana"]

    #selects a random word
    selected_word = random.choice(words)
    selected_word_array = []
    for x in range (word_length):
        selected_word_array.append(selected_word[x])
    
    #grids out the boxes
    box_list = []

    for x in range (word_length):
        row_box_list = []
        for y in range (6):
            willordle_box = character_box(game, y, x)
            row_box_list.append(willordle_box)
        box_list.append(row_box_list)

    return box_list

#fetches winrate
def fetch_winrate():

    global con
    global cur

    global userID

    #fetches winrate
    winrate = cur.execute("""SELECT winrate
                    FROM statistics
                    WHERE userID = ?""", (userID,))
    winrate = cur.fetchone()
    winrate = int(winrate[0])

    return winrate

#fetches winstreak
def fetch_winstreak():

    global con
    global cur

    global userID

    #fetches winstreak
    winstreak = cur.execute("""SELECT winstreak
                    FROM statistics
                    WHERE userID = ?""", (userID,))
    winstreak = cur.fetchone()
    winstreak = int(winstreak[0])

    return winstreak

#fetches gamesplayed
def fetch_gamesplayed():

    global con
    global cur

    global userID

    #fetches gamesplayed
    gamesplayed = cur.execute("""SELECT gamesplayed
                    FROM statistics
                    WHERE userID = ?""", (userID,))
    gamesplayed = cur.fetchone()
    gamesplayed = int(gamesplayed[0])

    return gamesplayed

#changes results if the player wins
def results_change():

    global con
    global cur

    global active_username
    global userID

    global win
    

    #fetches userID
    cur.execute("""SELECT userID
                    FROM accounts
                    WHERE username = ?""", (active_username,))
    userID = cur.fetchone()
    userID = int(userID[0])

    #fetches winrate
    cur.execute("""SELECT winrate
                    FROM statistics
                    WHERE userID = ?""", (userID,))
    winrate = cur.fetchone()
    winrate = int(winrate[0])

    #fetches winstreak
    cur.execute("""SELECT winstreak
                    FROM statistics
                    WHERE userID = ?""", (userID,))
    winstreak = cur.fetchone()
    winstreak = int(winstreak[0])

    #fetches gamesplayed
    cur.execute("""SELECT gamesplayed
                    FROM statistics
                    WHERE userID = ?""", (userID,))
    gamesplayed = cur.fetchone()
    gamesplayed = int(gamesplayed[0])

    #changes statistics
    if win == True:
        winrate = winrate + 1
        winstreak = winstreak + 1
        gamesplayed = gamesplayed + 1
    else:
        winstreak = 0
        gamesplayed = gamesplayed + 1
    
    cur.execute("""UPDATE statistics
                SET winrate = ?, winstreak = ?, gamesplayed = ?
                WHERE userID = ?""", (winrate, winstreak, gamesplayed, userID,))
    con.commit()

#attempts
def attempts_change():

    global con
    global cur
    
    global userID
    global attempts

    #fetches userID
    cur.execute("""SELECT userID
                    FROM accounts
                    WHERE username = ?""", (active_username,))
    userID = cur.fetchone()
    userID = int(userID[0])

    #fetches the correct attempts

    #1 attempt
    if attempts == 1:
        cur.execute("""SELECT attempts1
                    FROM attempts
                    WHERE userID = ?""", (userID,))
        attempts_count = cur.fetchone()
        attempts_count = int(attempts_count[0])

    #2 attempts
    elif attempts == 2:
        cur.execute("""SELECT attempts2
                    FROM attempts
                    WHERE userID = ?""", (userID,))
        attempts_count = cur.fetchone()
        attempts_count = int(attempts_count[0])

    #3 attempts
    elif attempts == 3:
        cur.execute("""SELECT attempts3
                    FROM attempts
                    WHERE userID = ?""", (userID,))
        attempts_count = cur.fetchone()
        attempts_count = int(attempts_count[0])

    #4 attempts 
    elif attempts == 4:
        cur.execute("""SELECT attempts4
                    FROM attempts
                    WHERE userID = ?""", (userID,))
        attempts_count = cur.fetchone()
        attempts_count = int(attempts_count[0])

    #5 attempts
    elif attempts == 5:
        cur.execute("""SELECT attempts5
                    FROM attempts
                    WHERE userID = ?""", (userID,))
        attempts_count = cur.fetchone()
        attempts_count = int(attempts_count[0])

    #6 attempts
    elif attempts == 6:
        cur.execute("""SELECT attempts6
                    FROM attempts
                    WHERE userID = ?""", (userID,))
        attempts_count = cur.fetchone()
        attempts_count = int(attempts_count[0])

    #fail
    else:
        return

    attempts_count = attempts_count + 1

    #updates attempts

    #1 attempt
    if attempts == 1:
        cur.execute("""UPDATE attempts
                SET attempts1 = ?
                WHERE userID = ?""", (attempts_count, userID,))

    #2 attempts   
    elif attempts == 2:
        cur.execute("""UPDATE attempts
                SET attempts2 = ?
                WHERE userID = ?""", (attempts_count, userID,))

    #3 attempts
    elif attempts == 3:
        cur.execute("""UPDATE attempts
                SET attempts3 = ?
                WHERE userID = ?""", (attempts_count, userID,))

    #4 attempts
    elif attempts == 4:
        cur.execute("""UPDATE attempts
                SET attempts4 = ?
                WHERE userID = ?""", (attempts_count, userID,))

    #5 attempts
    elif attempts == 5:
        cur.execute("""UPDATE attempts
                SET attempts5 = ?
                WHERE userID = ?""", (attempts_count, userID,))

    #6 attempts 
    elif attempts == 6:
        cur.execute("""UPDATE attempts
                SET attempts6 = ?
                WHERE userID = ?""", (attempts_count, userID,))
        
    con.commit()

#fetches attempts1
def fetch_attempts1():

    global con
    global cur

    global userID

    #fetches attempts1
    cur.execute("""SELECT attempts1
                    FROM attempts
                    WHERE userID = ?""", (userID,))
    attempts = cur.fetchone()
    attempts = int(attempts[0])

    return attempts

#fetches attempts2
def fetch_attempts2():

    global con
    global cur

    global userID

    #fetches attempts2
    cur.execute("""SELECT attempts2
                    FROM attempts
                    WHERE userID = ?""", (userID,))
    attempts = cur.fetchone()
    attempts = int(attempts[0])

    return attempts

#fetches attempts3
def fetch_attempts3():

    global con
    global cur

    global userID

    #fetches attempts3
    cur.execute("""SELECT attempts3
                    FROM attempts
                    WHERE userID = ?""", (userID,))
    attempts = cur.fetchone()
    attempts = int(attempts[0])

    return attempts

#fetches attempts4
def fetch_attempts4():

    global con
    global cur

    global userID

    #fetches attempts4
    cur.execute("""SELECT attempts4
                    FROM attempts
                    WHERE userID = ?""", (userID,))
    attempts = cur.fetchone()
    attempts = int(attempts[0])

    return attempts

#fetches attempts5
def fetch_attempts5():

    global con
    global cur

    global userID

    #fetches attempts5
    cur.execute("""SELECT attempts5
                    FROM attempts
                    WHERE userID = ?""", (userID,))
    attempts = cur.fetchone()
    attempts = int(attempts[0])

    return attempts

#fetches attempts6
def fetch_attempts6():

    global con
    global cur

    global userID

    #fetches attempts6
    cur.execute("""SELECT attempts6
                    FROM attempts
                    WHERE userID = ?""", (userID,))
    attempts = cur.fetchone()
    attempts = int(attempts[0])

    return attempts
    
#results screen window
def results_screen_window(window, win):

    ################
    #results screen#
    ################

    global lives
    global selected_word_array

    window.destroy()

    #intilise results
    results = Tk()
    results.configure(bg="#FFFDD0")
    results.geometry("720x720")
    results.title("Willordle")

    #top text for willordle
    logo_border = Frame(results, background = "orange", padx = 3, pady = 3)
    willordle = Label(logo_border, text = "Willordle", bg = "#FFFDD0", font = ("arial", 50))
    
    #picks betwean if you won or lost
    if win == True:
        status = "winner!"
    else:
        status = "better luck next time!"

    #getting the correct word
    correct_word = str(selected_word_array)
    correct_word = correct_word.replace("[","")
    correct_word = correct_word.replace("]","")
    correct_word = correct_word.replace(",","")
    correct_word = correct_word.replace(" ","")
    correct_word = correct_word.replace("'","")
    correct_word = "the word was " + correct_word
    
    results_text = Label(results, text = status, bg = "#FFFDD0", font = ("arial", 25), justify = "center")
    correct_word = Label(results, text = correct_word, bg = "#FFFDD0", font = ("arial", 15), justify = "center")

    #grid
    logo_border.grid(padx = 225, pady = 5, row = 0, column = 0, columnspan = 4)
    willordle.pack()

    results_text.grid(row = 1, column = 0, columnspan = 4)
    correct_word.grid(row = 2, column = 0, columnspan = 4)

    #calculates statistics
    results_change()

    winrate = fetch_winrate()
    winstreak = fetch_winstreak()
    gamesplayed = fetch_gamesplayed()

    winrate_stat = "win rate: " + str(winrate)
    winstreak_stat = "win streak: " + str(winstreak)
    gamesplayed_stat = "games played: " + str(gamesplayed)
    try:
        winpercentage_stat = "win percentage: " + str((winrate/gamesplayed)*100)[:5] + "%"
    except ZeroDivisionError:
        winpercentage_stat = "win percentage: 0%"
    
    #set of statistics
    winrate_text = Label(results, text = winrate_stat, bg = "#FFFDD0", font = ("arial", 15))
    winstreak_text = Label(results, text = winstreak_stat, bg = "#FFFDD0", font = ("arial", 15))
    gamesplayed_text = Label(results, text = gamesplayed_stat, bg = "#FFFDD0", font = ("arial", 15))
    winpercentage_text = Label(results, text = winpercentage_stat, bg = "#FFFDD0", font = ("arial", 15))

    #grid
    winrate_text.grid(row = 3, column = 0)
    winstreak_text.grid(row = 3, column = 1)
    gamesplayed_text.grid(row = 3, column = 2)
    winpercentage_text.grid(row = 3, column = 3)

    #calculates attempts
    attempts_change()
    attempts = [fetch_attempts1(), fetch_attempts2(), fetch_attempts3(), fetch_attempts4(), fetch_attempts5(), fetch_attempts6()]
                
    for x in range(6):
        attempts_stat = "attempts" + str(x+1) + ":" + str(attempts[x])
        attempts_text = Label(results, text = attempts_stat, bg = "#FFFDD0", font = ("arial", 15))
        attempts_text.grid(row = x+4, column = 0, columnspan = 4, pady = 15)

    #goes back to homepage
    goto_homepage_button = Button(results, text="back", padx=76, pady=10, command = lambda: homepage_window(results), font = "arial", borderwidth=5, bg = "#FFFDD0")
    results.bind("<Return>", lambda event: homepage_window(results))

    #exit
    leave_button = Button(results, text="exit", padx=82, pady=10, command = leave, font = "arial", borderwidth=5, bg = "#FFFDD0")

    #grid
    goto_homepage_button.grid(row = 11, column = 0, columnspan = 4, pady = 15)
    leave_button.grid(row = 12, column = 0, columnspan = 4, pady = 5)

#bases willordle game on word_length and willordle window
def willordle_game_window(window):

    ################
    #willordle base#
    ################

    global willordle_space
    global count_row

    global word_length

    window.destroy()

    count_row = 0
    
    #checks if word_length exist
    try:
        if word_length == 0:
            return
    except NameError:
        word_length = 5
        
    #initilise difficulty window
    game = Tk()
    game.configure(bg="#FFFDD0")
    game.geometry("720x1080")
    game.title("Willordle")


    answer = Entry(game, bg = "#FFFDD0", borderwidth = 5, width = 35, font = "arial")
    submit = Button(game, text="submit answer", padx=95, pady=10, command = lambda: check_word(game, answer, submit), font = "arial", borderwidth=5, bg = "#FFFDD0")

    #keyboard inputs
    game.bind("<Return>", lambda event: check_word(game, answer, submit))
    
    #figues out which difficuilty it should be on and places boxes
    game_frame = Frame(game, background = "#FFFDD0")
    game_frame.grid(row=2)
    
    box_list = willordle_box_intilisation(game_frame)

    #grid for willordle game
    answer.grid(row = 9, column = 0)
    submit.grid(row = 10, column = 0, pady = 5)

    game.mainloop()

#difficuilty select
def difficulty_window(window):

    window.destroy()

    ####################
    #difficuilty select#
    ####################

    #initilise difficulty window
    difficulty = Tk()
    difficulty.configure(bg="#FFFDD0")
    difficulty.geometry("720x720")
    difficulty.title("Willordle")

    #top text for difficuilty
    logo_border = Frame(difficulty, background = "orange", padx = 3, pady = 3)
    willordle = Label(logo_border, text = "Willordle", bg = "#FFFDD0", font = ("arial", 50))
    difficulty_text = Label(difficulty, text = "difficulty select", bg = "#FFFDD0", font = ("arial", 25))

    #scaler for difficuilty
    difficulty_scale_text = Label(difficulty, text = "pick a word length", bg = "#FFFDD0", justify = "center", font = ("arial", 15))
    difficulty_scale = Scale(difficulty, from_ = 4, to = 6, orient=HORIZONTAL, bg="#FFFDD0", width = 20, length = 300)

    #buttons to pick difficuilty
    select_difficuilty = Button(difficulty, text="select as word length", padx=100, pady=10, command = lambda: difficuilty_selector(difficulty_scale, difficulty), font = "arial", borderwidth=5, bg = "#FFFDD0")
    randomise_difficuilty = Button(difficulty, text="randomise word length", padx=95, pady=10, command = lambda: difficuilty_selector(random.randint(4,6), difficulty), font = "arial", borderwidth=5, bg = "#FFFDD0")
    difficulty.bind("<Return>", lambda event: difficuilty_selector(difficulty_scale, difficulty))

    #pack for home page
    logo_border.pack(pady = 10)
    willordle.pack()
    difficulty_text.pack()

    difficulty_scale_text.pack()
    difficulty_scale.pack()

    select_difficuilty.pack(pady = 5)
    randomise_difficuilty.pack(pady = 5)

#tutorial
def tutorial_window(window):

    window.destroy()

    ##########
    #tutorial#
    ##########

    #initilise tutorial window
    tutorial = Tk()
    tutorial.configure(bg="#FFFDD0")
    tutorial.geometry("720x720")
    tutorial.title("Willordle")

    #top text for login
    logo_border = Frame(tutorial, background = "orange", padx = 3, pady = 3)
    willordle = Label(logo_border, text = "Willordle", bg = "#FFFDD0", font = ("arial", 50))
    tutorial_text = Label(tutorial, text = "how to play", bg = "#FFFDD0", font = ("arial", 25))

    #turtorial description (text description written by chatGPT)
    tutorial_border = Frame(tutorial, background = "green", padx = 3, pady = 3)
    tutorial_description = Label(tutorial_border, text = ("Wordle is a fun word puzzle game where players have"
                                                      "\n" "six attempts to guess a word ranging from 4-6 letters."
                                                      "\n" "To start, you enter any word as your first guess. After"
                                                      "\n" "each guess, the letters are color-coded to provide"
                                                      "\n" "feedback: green indicates a correct letter in the right"
                                                      "\n" "position, orange signifies a correct letter in the wrong"
                                                      "\n" "position, and grey shows that the letter is not in the"
                                                      "\n" "word at all. Using this feedback, you can refine your"
                                                      "\n" "guesses, aiming to use letters you haven't tried yet to"
                                                      "\n" "gather more information. Continue guessing until you"
                                                      "\n" "either identify the word or use up your six attempts. If"
                                                      "\n" "you guess the word within the allowed tries, you win;"
                                                      "\n" "otherwise, you'll see the correct word at the end. It’s a"
                                                      "\n" "great way to challenge your vocabulary, spelling and"
                                                      "\n" "deduction skills! Enjoy playing!"), bg = "#FFFDD0", justify = "center", font = ("arial", 15))

    #explination text
    green_explination = Label(tutorial, text = "correct letter", bg = "#FFFDD0", font = ("arial", 20))
    orange_explination = Label(tutorial, text = "in the word", bg = "#FFFDD0", font = ("arial", 20))
    grey_explination = Label(tutorial, text = "not in the word", bg = "#FFFDD0", font = ("arial", 20))
    
    #frames
    green_border = Frame(tutorial, background = "green", padx = 3, pady = 3)
    orange_border = Frame(tutorial, background = "orange", padx = 3, pady = 3)
    grey_border = Frame(tutorial, background = "gray", padx = 3, pady = 3)

    #example letters
    green_example = Label(green_border, text = " S ", bg = "#FFFDD0", font = ("arial", 20))
    orange_example = Label(orange_border, text = " S ", bg = "#FFFDD0", font = ("arial", 20))
    grey_example = Label(grey_border, text = " S ", bg = "#FFFDD0", font = ("arial", 20))

    #says "go for all green"
    cheer_border = Frame(tutorial, background = "green", padx = 3, pady = 3)
    cheer_text = Label(cheer_border, text = ("go for all green!"), bg = "#FFFDD0", justify = "center", font = ("arial", 15))

    #goes to home page
    goto_homepage_button = Button(tutorial, text="back", padx=76, pady=10, command = lambda: homepage_window(tutorial), font = "arial", borderwidth=5, bg = "#FFFDD0")
    tutorial.bind("<Return>", lambda event: homepage_window(tutorial))

    #grid for tutorial
    logo_border.grid(padx = 225, pady = 10, row = 0, column = 0, columnspan=3)
    willordle.pack()
    tutorial_text.grid(row = 1, column = 0, columnspan=3)

    tutorial_border.grid(row = 2, column = 0, columnspan=3)
    tutorial_description.pack()

    green_explination.grid(row = 3, column = 0, pady = 5)
    orange_explination.grid(row = 3, column = 1, pady = 5)
    grey_explination.grid(row = 3, column = 2, pady = 5)

    green_border.grid(row = 4, column = 0, pady = 5)
    green_example.pack()

    orange_border.grid(row = 4, column = 1, pady = 5)
    orange_example.pack()

    grey_border.grid(row = 4, column = 2, pady =5)
    grey_example.pack()

    cheer_border.grid(pady = 5, row = 5, column = 0, columnspan=3)
    cheer_text.pack()

    goto_homepage_button.grid(pady = 5, row = 6, column = 0, columnspan=3)

    tutorial.mainloop()

#logout the account
def logout(window):

    global active_username
    active_username = ""
    login_window(window)

#the home page
def homepage_window(window):

    global active_username
    
    window.destroy()

    ###########
    #home page#
    ###########

    #initilise home page window
    home = Tk()
    home.configure(bg="#FFFDD0")
    home.geometry("720x720")
    home.title("Willordle")

    #top text for login
    logo_border = Frame(home, background = "orange", padx = 3, pady = 3)
    willordle = Label(logo_border, text = "Willordle", bg = "#FFFDD0", justify = "center", font = ("arial", 50))
    homepage_text = Label(home, text = "homepage", bg = "#FFFDD0", font = ("arial", 25))

    #welcome text
    welcome_text = Label(home, text = ("welcome to willordle "+active_username+"!"), bg = "#FFFDD0", font = ("arial", 15))

    #goto buttons
    goto_wordle_game_button = Button(home, text="play", padx=100, pady=10, command = lambda: willordle_game_window(home), font = "arial", borderwidth=5, bg = "#FFFDD0")
    goto_difficulty_button = Button(home, text="difficulty select", padx=65, pady=10, command = lambda: difficulty_window(home), font = "arial", borderwidth=5, bg = "#FFFDD0")
    goto_tutorial_button = Button(home, text="how to play", padx=76, pady=10, command = lambda: tutorial_window(home), font = "arial", borderwidth=5, bg = "#FFFDD0")

    #logout
    logout_button = Button(home, text="logout", padx=93, pady=10, command = lambda: logout(home), font = "arial", borderwidth=5, bg = "#FFFDD0")

    #exit
    leave_button = Button(home, text="exit", padx=103, pady=10, command = leave, font = "arial", borderwidth=5, bg = "#FFFDD0")

    #keyboard inputs
    home.bind("<Return>", lambda event: willordle_game_window(home))
    
    #pack for home page
    logo_border.pack(pady = 10)
    willordle.pack()
    homepage_text.pack()

    welcome_text.pack()

    goto_wordle_game_button.pack(pady = 5)
    goto_difficulty_button.pack(pady = 5)
    goto_tutorial_button.pack(pady = 5)
    
    logout_button.pack(pady = 5)
    
    leave_button.pack(pady = 5)

    home.mainloop()
    
#entering the login page
def login_window(window):
    
    global attempt

    global login_button
    global goto_signup_button
    
    attempt = 5

    window.destroy()

    #######
    #login#
    #######

    #initilise login window
    login = Tk()
    login.configure(bg="#FFFDD0")
    login.geometry("720x720")
    login.title("Willordle")

    #top text for login
    logo_border = Frame(login, background = "orange", padx = 3, pady = 3)
    willordle = Label(logo_border, text = "Willordle", bg = "#FFFDD0", justify = "center", font = ("arial", 50))
    login_text = Label(login, text = "login", bg = "#FFFDD0", font = ("arial", 25))

    #enter username for login
    username_text = Label(login, text = "username", bg = "#FFFDD0", justify = "center", font = ("arial", 15))
    username = Entry(login, bg = "#FFFDD0", borderwidth = 5, width = 35, font = "arial")

    #enter password for login
    password_text = Label(login, text = "password", bg = "#FFFDD0", justify = "center", font = ("arial", 15))
    password = Entry(login, bg = "#FFFDD0", borderwidth = 5, width = 35, show="*", font = "arial")

    #buttons for sign up
    login_button = Button(login, text = "login account", padx = 79.1, pady = 10, command = lambda: verify_data(username, password, login), font = "arial", borderwidth=5, bg = "#FFFDD0")
    goto_signup_button = Button(login, text="sign up for an account", padx=47, pady=10, command = lambda: signup_window(login), font = "arial", borderwidth=5, bg = "#FFFDD0")

    #exit
    leave_button = Button(login, text="exit", padx=112, pady=10, command = leave, font = "arial", borderwidth = 5, bg = "#FFFDD0")

    #enter button to log in
    login.bind("<Return>", lambda event: verify_data(username, password, login))

    #pack for login
    logo_border.pack(pady = 10)
    willordle.pack()
    login_text.pack()

    username_text.pack()
    username.pack()
    password_text.pack()
    password.pack()

    login_button.pack(pady = 5)
    goto_signup_button.pack(pady = 5)
    leave_button.pack(pady = 5)

    login.mainloop()

def signup_window(window):

    window.destroy()
    
    #########
    #sign up#
    #########

    #initilise sign up window
    sign = Tk()
    sign.configure(bg="#FFFDD0")
    sign.geometry("720x720")
    sign.title("Willordle")

    #top text for sign up
    logo_border = Frame(sign, background = "orange", padx=3, pady=3)
    willordle = Label(logo_border, text = "Willordle", bg = "#FFFDD0", justify = "center", font = ("arial", 50))
    signup_text = Label(sign, text = "sign up", bg = "#FFFDD0", font = ("arial", 25))

    #enter username for sign up
    username_text = Label(sign, text = "username", bg = "#FFFDD0", justify = "center", font = ("arial", 15))
    username = Entry(sign, bg = "#FFFDD0", borderwidth=5, width = 35, font = "arial", text = "")

    #enter password for sign up
    password_text = Label(sign, text = "password", bg = "#FFFDD0", justify = "center", font = ("arial", 15))
    password = Entry(sign, bg = "#FFFDD0", borderwidth=5, width = 35, show="*", font = "arial", text = "")

    #enter and confirm password for sign up
    confirm_password_text = Label(sign, text = "confirm password", bg = "#FFFDD0", justify = "center", font = ("arial", 15))
    confirm_password  = Entry(sign, bg = "#FFFDD0", borderwidth=5, width = 35, show="*", font = "arial", text = "")

    #buttons for sign up
    signup_button = Button(sign, text="sign up account", padx=45, pady=10, command = lambda: check_data(username, password, confirm_password, sign), font = "arial", borderwidth=5, bg = "#FFFDD0")
    goto_login_button = Button(sign, text="log into account", padx=45, pady=10, command = lambda: login_window(sign), font = "arial", borderwidth=5, bg = "#FFFDD0")

    #exit
    leave_button = Button(sign, text="exit", padx=87, pady=10, command = leave, font = "arial", borderwidth=5, bg = "#FFFDD0")

    #enter button to sign up
    sign.bind("<Return>", lambda event: check_data(username, password, confirm_password, sign))

    #pack for sign up
    logo_border.pack(pady = 10)
    willordle.pack()
    signup_text.pack()

    username_text.pack()
    username.pack()

    password_text.pack()
    password.pack()

    confirm_password_text.pack()
    confirm_password.pack()

    signup_button.pack(pady = 5)
    goto_login_button.pack(pady = 5)
    leave_button.pack(pady = 5)

    sign.mainloop()

def startup_window():

    ################
    #startup window#
    ################

    #initilisation for start window
    start = Tk()
    start.configure(bg="#FFFDD0")
    start.geometry("720x720")
    start.title("Willordle")

    #top text for start up
    logo_border = Frame(start, background = "orange", padx=3, pady=3)
    willordle = Label(logo_border, text = "Willordle", bg = "#FFFDD0", justify = "center", font = ("arial", 50))
    credit = Label(start, text = "a game made by Luke Fabella", bg = "#FFFDD0", justify = "center", font = ("arial", 10))
    asking = Label(start, text = "please select an option below", bg = "#FFFDD0", justify = "center", font = ("arial", 15))

    #buttons for sign up
    goto_signup_account = Button(start, text="sign up for an account", padx=45, pady=10, command = lambda: signup_window(start), font = "arial", borderwidth=5, bg = "#FFFDD0")
    goto_login_button = Button(start, text="log into account", padx=67, pady=10, command = lambda: login_window(start), font = "arial", borderwidth=5, bg = "#FFFDD0")

    #exit
    leave_button = Button(start, text="exit", padx=110, pady=10, command = leave, font = "arial", borderwidth=5, bg = "#FFFDD0")

    #pack for start page
    logo_border.pack(pady = 10)
    willordle.pack()
    credit.pack()
    asking.pack()
    
    goto_signup_account.pack(pady = 5)
    goto_login_button.pack(pady = 5)

    leave_button.pack(pady = 5)

    start.mainloop()

#main
database_initilise()
startup_window()
con.close()
