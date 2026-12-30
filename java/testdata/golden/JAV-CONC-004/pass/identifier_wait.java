// java-kind: library

package com.example;

public class IdentifierWait {
    private int wait = 1;

    int total() {
        int local = wait + this.wait;
        return local;
    }
}
