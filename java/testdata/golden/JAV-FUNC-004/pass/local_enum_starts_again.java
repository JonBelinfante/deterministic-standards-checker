// java-kind: library

package com.example;

public class LocalEnumStartsAgain {
    void run(int n) {
        if (n > 0) {
            if (n > 1) {
                enum Mode {
                    ON;

                    void help(int value) {
                        if (value > 2) {
                            if (value > 3) {
                                if (value > 4) {
                                    LocalEnumStartsAgain.step();
                                }
                            }
                        }
                    }
                }
                Mode.ON.help(n);
            }
        }
    }

    static void step() {
    }
}
