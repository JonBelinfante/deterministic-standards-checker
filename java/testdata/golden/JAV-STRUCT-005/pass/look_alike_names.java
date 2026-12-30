// java-kind: library

package com.example;

public class LookAlikeNames {
    private int main = 0;

    void run(String[] args) {
        int main = 1;
        Other.main(args);
        mainLoop(main);
    }

    void mainLoop(int count) {
    }

    void Main() {
    }
}
