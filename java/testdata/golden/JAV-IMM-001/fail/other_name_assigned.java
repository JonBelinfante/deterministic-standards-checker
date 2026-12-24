// java-kind: library

package com.example;

public class OtherNameAssigned {
    private int count = 0;
    private int total;

    public void add(int amount) {
        total = amount;
    }

    public int count() {
        return count;
    }
}
