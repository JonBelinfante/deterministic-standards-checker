// java-kind: library

package com.example;

public class AssignedTwiceInConstructor {
    private int level;

    public AssignedTwiceInConstructor() {
        level = 1;
        level = 2;
    }

    public int level() {
        return level;
    }
}
