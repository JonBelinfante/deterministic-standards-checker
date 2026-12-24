// java-kind: library

package com.example;

public class LocalInterfaceStartsAgain {
    void run(int n) {
        if (n > 0) {
            if (n > 1) {
                interface Helper {
                    default void help(int value) {
                        if (value > 2) {
                            if (value > 3) {
                                if (value > 4) {
                                    LocalInterfaceStartsAgain.step();
                                }
                            }
                        }
                    }
                }
                Helper helper = new Helper() {
                };
                helper.help(n);
            }
        }
    }

    static void step() {
    }
}
