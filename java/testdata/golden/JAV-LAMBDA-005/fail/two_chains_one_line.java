// java-kind: library

package com.example;

import java.util.List;

public class TwoChainsOneLine {
    void run(List<String> a, List<String> b) {
        use(a.stream().f().g().h().i().j().k().l(), b.stream().f().g().h().i().j().k().l());
    }

    void use(Object first, Object second) {
    }
}
