// java-kind: library

package com.example;

public final class OtherTargetAssignment {
    private final String name;
    private final int count;

    public OtherTargetAssignment(String name, int count) {
        Holder.name = name;
        this.count = count;
    }

    public String name() {
        return name;
    }

    public int count() {
        return count;
    }
}
