// java-kind: library

package com.example;

public class OtherConstructsNotLevels {
    void run(int n) {
        if (n > 0) {
            if (n > 1) {
                {
                    outer:
                    if (n > 2) {
                        String size = n > 3 ? "big" : "small";
                        step(size);
                    }
                }
            }
        }
    }

    void step(String size) {
    }
}
