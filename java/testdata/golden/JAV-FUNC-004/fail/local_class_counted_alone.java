// java-kind: library

package com.example;

public class LocalClassCountedAlone {
    void run(int n) {
        class Helper {
            void help() {
                if (n > 1) {
                    if (n > 2) {
                        if (n > 3) {
                            if (n > 4) {
                                step();
                            }
                        }
                    }
                }
            }
        }
        new Helper().help();
    }

    void step() {
    }
}
