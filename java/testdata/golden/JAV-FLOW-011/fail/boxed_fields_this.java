// java-kind: library

package com.example;

public class BoxedFieldsThis {
    private Integer first;
    private Integer second;

    boolean same() {
        return this.first == this.second;
    }

    boolean sameAsParameter(Integer second) {
        return this.first == second;
    }

    boolean sameAsName() {
        return second == this.first;
    }
}
