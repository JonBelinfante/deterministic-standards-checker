// java-kind: library

package com.example;

public class StatementAfterSuper extends Base {
    StatementAfterSuper(int size) {
        super(size);
        check(size);
    }
}
