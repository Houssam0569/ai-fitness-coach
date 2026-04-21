import matplotlib.pyplot as plt

def plot_progress(history):

    if len(history) == 0:
        print("No data to display")
        return

    scores = [h["score"] for h in history]
    dates = [h["date"] for h in history]

    plt.figure()
    plt.plot(scores, marker='o')

    plt.title("Performance Progress")
    plt.xlabel("Sessions")
    plt.ylabel("Score")

    plt.xticks(range(len(dates)), dates, rotation=45)

    plt.tight_layout()
    plt.show()
    print("analu")