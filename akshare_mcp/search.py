import akshare as ak
from .utils import ak_cache


def ak_search(symbol=None, keyword=None, market=None):
    """
    在多个市场和数据源中搜索股票/基金信息

    该函数会遍历多个市场（上证、深证、港股、美股）和数据源（AkShare提供的不同接口），
    尝试通过股票代码或关键词查找匹配的证券信息。

    搜索策略：
    1. 精确匹配：首先尝试将 symbol 与证券代码精确匹配（不区分大小写）
    2. 完全匹配：将 keyword 与证券代码或证券名称完全匹配（不区分大小写）
    3. 部分匹配：如果 keyword 长度 >= 4，则在证券名称中查找包含该关键词的项
    4. 前缀匹配：查找证券名称以 keyword 开头的项

    参数：
        symbol (str, optional): 股票代码，用于精确匹配。例如 "600519", "AAPL"
        keyword (str, optional): 搜索关键词，可以是股票代码或公司名称的一部分。例如 "茅台", "Apple"
        market (str, optional): 限定搜索的市场范围。可选值: "sh"(上证), "sz"(深证), "hk"(港股), "us"(美股)
                               如果为 None，则在所有市场中搜索

    返回：
        pandas.Series or None: 如果找到匹配项，返回包含证券详细信息的 pandas.Series 对象；
                               如果未找到，返回 None

    数据源说明：
        - 上证/深证A股：stock_info_a_code_name, stock_info_sh_name_code, stock_info_sz_name_code
        - 港股：stock_hk_spot, stock_hk_spot_em
        - 美股：get_us_stock_name
        - ETF基金：fund_etf_spot_ths, fund_info_index_em, fund_etf_spot_em

    注意：
        - 该函数使用缓存机制（86400秒 = 24小时），避免频繁请求远程数据
        - 搜索按照市场列表顺序进行，找到第一个匹配项即返回
        - symbol 和 keyword 至少需要提供一个

    示例：
        >>> # 通过股票代码精确查找
        >>> result = ak_search(symbol="600519", market="sh")

        >>> # 通过关键词模糊查找
        >>> result = ak_search(keyword="茅台")

        >>> # 限定市场范围查找
        >>> result = ak_search(keyword="AAPL", market="us")
    """
    markets = [
        ["sh", ak.stock_info_a_code_name, "code", "name"],
        ["sh", ak.stock_info_sh_name_code, "证券代码", "证券简称"],
        ["sz", ak.stock_info_sz_name_code, "A股代码", "A股简称"],
        ["hk", ak.stock_hk_spot, "代码", "中文名称"],
        ["hk", ak.stock_hk_spot_em, "代码", "名称"],
        ["us", ak.get_us_stock_name, "symbol", "cname"],
        ["us", ak.get_us_stock_name, "symbol", "name"],
        ["sh", ak.fund_etf_spot_ths, "基金代码", "基金名称"],
        ["sz", ak.fund_etf_spot_ths, "基金代码", "基金名称"],
        ["sh", ak.fund_info_index_em, "基金代码", "基金名称"],
        ["sz", ak.fund_info_index_em, "基金代码", "基金名称"],
        ["sh", ak.fund_etf_spot_em, "代码", "名称"],
        ["sz", ak.fund_etf_spot_em, "代码", "名称"],
    ]
    for m in markets:
        if market and market != m[0]:
            continue
        all = ak_cache(m[1], ttl=86400, ttl2=86400*7)
        if all is None or all.empty:
            continue
        for _, v in all.iterrows():
            code, name = str(v[m[2]]).upper(), str(v[m[3]]).upper()
            if symbol and symbol.upper() == code:
                return v
            if keyword and keyword.upper() in [code, name]:
                return v
        for _, v in all.iterrows() if keyword else []:
            name = str(v[m[3]])
            if len(keyword) >= 4 and keyword in name:
                return v
            if name.startswith(keyword):
                return v
    return None
