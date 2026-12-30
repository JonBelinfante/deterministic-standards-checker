// java-kind: library

package com.example;

public class LocalClassStartsAgain {
    void run(int n) {
        if (n > 0) {
            if (n > 1) {
                class Helper {
                    void help() {
                        if (n > 2) {
                            if (n > 3) {
                                if (n > 4) {
                                    step();
                                }
                            }
                        }
                    }
                }
                new Helper().help();
            }
        }
    }

    void step() {
    }
}
