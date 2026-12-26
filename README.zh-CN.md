# 二分指数为 3 的无三角形 snark 的局部不规则二边着色

[英文首页](README.md) · [论文 PDF](paper/IndexThree.pdf) · [定理依赖图](docs/proof-map.md) · [复现指南](REPRODUCTION.md) · [自动验证](https://github.com/averwyn/snarks-bipartite-index-three/actions/workflows/verify.yml) · [下载 v1.0.0](https://github.com/averwyn/snarks-bipartite-index-three/releases/tag/v1.0.0)

**定理 1** 给出二分指数为 3 的无三角形 snark 的局部不规则二边着色证明，允许一般二边割。二分指数指使图变成二分图所需删除的最少边数。更高二分指数的一般问题仍在[后续研究](https://github.com/averwyn/snark-coloring-notes)中讨论。

## 怎样复核

在仓库根目录使用 Python 3.10 或更高版本，保留断言。

```sh
cd supplement
python -B run_checks.py --quick
```

默认自动验证核对文件清单和六份证书，覆盖 3,552,572 个组合及额外 236 个见证。在同一目录执行 `python -B run_checks.py --rebuild` 可加跑独立检查、错误注入测试，并重新生成六份证书进行逐字节比较。任意阶图如何归约到有限情形，需要结合正文第 2 至 11 节审阅。

## 引用与许可

本稿由 OpenAI Codex 辅助研究、写作和验证，尚未经过期刊同行评议。数学结论请引用论文标题、版本和定理编号。验证软件的引用信息见 [CITATION.cff](CITATION.cff)。

原创 Python、C++ 源码采用 [MIT 许可证](LICENSE-MIT)，适用于 v1.0.0 中内容相同的代码。论文、独立文档、数据和另存的证书保留权利。详见[授权范围](LICENSE)。
