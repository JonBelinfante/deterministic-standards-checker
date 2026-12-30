// java-kind: library

package com.example;

public class LocalInterfaceCountedAlone {
    void run(int n) {
        interface Helper {
            default void help(int value) {
                if (value > 1) {
                    if (value > 2) {
                        if (value > 3) {
                            if (value > 4) {
                                LocalInterfaceCountedAlone.step();
                            }
                        }
                    }
                }
            }
        }
        Helper helper = new Helper() {
        };
        helper.help(n);
    }

    static void step() {
    }
}
