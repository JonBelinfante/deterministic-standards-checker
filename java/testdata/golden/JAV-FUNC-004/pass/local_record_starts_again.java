// java-kind: library

package com.example;

public class LocalRecordStartsAgain {
    void run(int n) {
        if (n > 0) {
            if (n > 1) {
                record Helper(int value) {
                    void help() {
                        if (value > 2) {
                            if (value > 3) {
                                if (value > 4) {
                                    LocalRecordStartsAgain.step();
                                }
                            }
                        }
                    }
                }
                new Helper(n).help();
            }
        }
    }

    static void step() {
    }
}
