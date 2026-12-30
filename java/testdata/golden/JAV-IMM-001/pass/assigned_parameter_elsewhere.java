// java-kind: library

package com.example;

public class AssignedParameterElsewhere {
    private int count = 0;

    public int count() {
        return count;
    }

    public int clamp(int count) {
        count = 1;
        return count;
    }
}
