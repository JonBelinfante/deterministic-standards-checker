// java-kind: library

package com.example;

public class StatementBeforeSuper extends Base {
    StatementBeforeSuper(int size) {
        check(size);
        super(size);
    }
}
