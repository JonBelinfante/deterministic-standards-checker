// java-kind: library

package com.example;

import java.util.List;

public class AnonymousClassMethod {
    interface Source {
        List<String> read();
    }

    public Source make() {
        return new Source() {
            public List<String> read() {
                return null;
            }
        };
    }
}
