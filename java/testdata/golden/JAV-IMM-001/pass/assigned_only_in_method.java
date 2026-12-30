// java-kind: library

package com.example;

public class AssignedOnlyInMethod {
    private int count;

    public void setCount(int count) {
        this.count = count;
    }

    public int count() {
        return count;
    }
}
