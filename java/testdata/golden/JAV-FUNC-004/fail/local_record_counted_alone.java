// java-kind: library

package com.example;

public class LocalRecordCountedAlone {
    void run(int n) {
        record Helper(int value) {
            void help() {
                if (value > 1) {
                    if (value > 2) {
                        if (value > 3) {
                            if (value > 4) {
                                LocalRecordCountedAlone.step();
                            }
                        }
                    }
                }
            }
        }
        new Helper(n).help();
    }

    static void step() {
    }
}
