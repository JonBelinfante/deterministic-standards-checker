// java-kind: library

package com.example;

public class LocalEnumCountedAlone {
    void run(int n) {
        enum Mode {
            ON;

            void help(int value) {
                if (value > 1) {
                    if (value > 2) {
                        if (value > 3) {
                            if (value > 4) {
                                LocalEnumCountedAlone.step();
                            }
                        }
                    }
                }
            }
        }
        Mode.ON.help(n);
    }

    static void step() {
    }
}
