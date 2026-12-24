// java-kind: library

package com.example;

public class NullByOtherForms {
    public String choose(boolean flag) {
        return flag ? null : "";
    }

    public String hold() {
        String none = null;
        return none;
    }
}
