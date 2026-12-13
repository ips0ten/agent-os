from game import Round


MESSAGES = {"playing": "الجولة مستمرة", "won": "وصلت إلى الفنار", "lost": "سقطت في الماء"}


def play():
    print("اعبر إلى الفنار B. الرمز @ موقعك، و ~ ماء. لديك قفزة واحدة.")
    print("w: خطوة | j: قفزة فوق خانة | r: إعادة البدء | q: خروج")
    state = Round()
    while True:
        print(state.board())
        print(f"{MESSAGES[state.outcome]} | قفزات متبقية: {state.jumps}")
        try:
            action = input().strip().lower()
        except EOFError:
            break
        if action == "q":
            break
        if action == "r":
            state = Round()
        elif action not in ("w", "j"):
            print("اكتب w أو j أو r أو q.")
        elif state.outcome != "playing":
            print("انتهت الجولة. اكتب r للبدء مجددًا.")
        elif action == "j" and not state.jumps:
            print("نفدت القفزات. يمكنك المشي.")
        else:
            state = state.move(action)


if __name__ == "__main__":
    play()
