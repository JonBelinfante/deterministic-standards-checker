// java-kind: library

package com.example;

public class NotPrivate {
    int packageCount = 0;
    protected int protectedCount = 0;
    public int publicCount = 0;

    public int total() {
        return packageCount + protectedCount + publicCount;
    }
}
