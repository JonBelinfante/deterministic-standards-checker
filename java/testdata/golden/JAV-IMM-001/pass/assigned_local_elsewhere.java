// java-kind: library

package com.example;

public class AssignedLocalElsewhere {
    private int count = 0;

    public int count() {
        return count;
    }

    public int local() {
        int count = 0;
        count = 1;
        return count;
    }
}
