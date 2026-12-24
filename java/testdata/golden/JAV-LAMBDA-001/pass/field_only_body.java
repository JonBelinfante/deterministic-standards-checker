// java-kind: library

package com.example;

public class FieldOnlyBody {
    Runnable make() {
        return new Runnable() {
            int count;
        };
    }
}
