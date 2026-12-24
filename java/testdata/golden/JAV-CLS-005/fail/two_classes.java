// java-kind: library

package com.example;

public class FirstClass {
    @Override
    public boolean equals(Object other) {
        return other != null;
    }
}

class SecondClass {
    @Override
    public int hashCode() {
        return 1;
    }
}
