// java-kind: library

package com.example;

public class ExtraStatementInBlock {
    boolean check(int n) {
        if (n > 0) {
            log();
            return true;
        }
        return false;
    }

    void log() {
    }
}
