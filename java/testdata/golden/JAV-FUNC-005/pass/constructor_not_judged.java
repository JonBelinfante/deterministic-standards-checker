// java-kind: library

package com.example;

public class ConstructorNotJudged {
    private int size;

    ConstructorNotJudged(int n) {
        if (n == 1) {
            size = n;
            return;
        }
        if (n == 2) {
            size = n;
            return;
        }
        if (n == 3) {
            size = n;
            return;
        }
        if (n == 4) {
            size = n;
            return;
        }
        if (n == 5) {
            size = n;
            return;
        }
        size = 0;
    }
}
