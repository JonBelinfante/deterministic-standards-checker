// java-kind: library

package com.example;

public class TwoStatementsBeforeSuper extends Base {
    TwoStatementsBeforeSuper(int size) {
        check(size);
        log(size);
        super(size);
    }
}
