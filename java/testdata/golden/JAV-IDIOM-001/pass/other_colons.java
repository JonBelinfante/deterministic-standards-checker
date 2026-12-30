// java-kind: library

package com.example;

public class OtherColons {
    int run(int[] codes) {
        int total = 0;
        outer:
        for (int code : codes) {
            assert code > 0 : "positive";
            if (code == 2) {
                continue outer;
            }
            total += code;
        }
        return total;
    }

    interface Step {
        default void run() {
        }
    }
}
