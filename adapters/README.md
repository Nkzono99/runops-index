# adapters

外部のシミュレータのために、この索引で用意する runops adapter の package を置きます
（`simulators/<name>.toml` の `provided_by = "index"`）。1 package 1 directory で、directory 名は
adapter 名と同じにします。

```text
adapters/<name>/
  pyproject.toml   # name = "runops-adapter-<name>"、[project.entry-points."runops.adapters"] <name> = "..."
  src/runops_adapter_<name>/__init__.py
  tests/
```

まだありません。
