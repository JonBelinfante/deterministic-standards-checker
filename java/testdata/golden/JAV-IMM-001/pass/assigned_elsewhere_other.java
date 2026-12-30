// java-kind: library

package com.example;

public class AssignedElsewhereOther {
    private int count = 0;

    public void copyTo(AssignedElsewhereOther other) {
        other.count = count;
    }

    public int count() {
        return count;
    }
}
